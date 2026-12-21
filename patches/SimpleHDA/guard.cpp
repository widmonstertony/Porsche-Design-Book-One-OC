// Book One: do not probe the display codec if both known external pipes are idle.
// Inspect the three siblings on each timer tick so plugging in a dock resumes polling.
// Incomplete topology, reconfiguration or active output => keep upstream behavior.
static bool bookOneDisplayCodec(VoodooHDADevice *d)
{
    if (d->mDeviceId != 0x9d718086U || d->mSubDeviceId != 0x1147152dU ||
        d->mLayoutId != 71 || !d->mCodecs[2])
        return false;
    const Codec *c = d->mCodecs[2];
    return c->cad == 2 && c->vendorId == 0x8086 && c->deviceId == 0x280b;
}
// Once any display engine has been activated, keep the original power path.
static bool bookOneNeverActive(VoodooHDADevice *d)
{
    if (d->mNumHDMIEngines != 3) return false;
    for (int i=0; i<3; ++i)
        if (d->mHDMIEngines[i].cad != 2 || d->mHDMIEngines[i].activated) return false;
    return true;
}
static bool bookOneIdlePipes(IOPCIDevice *audio)
{
    if (!audio || audio->isInactive()) return false;
    IORegistryEntry *bus = audio->copyParentEntry(gIOServicePlane);
    if (!bus) return false;
    OSIterator *devices = bus->getChildIterator(gIOServicePlane);
    bus->release();
    if (!devices) return false;
    unsigned seen = 0;
    bool valid = true;
    while (OSObject *obj = devices->getNextObject()) {
        IOService *gpu = OSDynamicCast(IOService, obj);
        if (!gpu || !gpu->getName() || strcmp(gpu->getName(), "IGPU") != 0) continue;
        OSIterator *frames = gpu->getChildIterator(gIOServicePlane);
        if (!frames) { valid = false; break; }
        while (OSObject *child = frames->getNextObject()) {
            IOService *fb = OSDynamicCast(IOService, child);
            if (!fb || !fb->metaCast("AppleIntelFramebuffer")) continue;
            uint32_t idx = 0;
            if (fb->isInactive() || !shda::voodooProperty(fb,"IOFBDependentIndex",idx) ||
                idx > 2 || (seen & (1U << idx))) { valid = false; break; }
            seen |= 1U << idx;
            if (idx == 0) continue;
            OSObject *clock = fb->copyProperty("IOFBCurrentPixelClock");
            OSObject *pixel = fb->copyProperty("IOFBCurrentPixelCount");
            if (clock || pixel) valid = false;
            if (clock) clock->release();
            if (pixel) pixel->release();
            if (!valid) break;
            OSIterator *clients = fb->getChildIterator(gIOServicePlane);
            if (!clients) { valid = false; break; }
            while (OSObject *client = clients->getNextObject()) {
                if (client->metaCast("IODisplayConnect")) { valid = false; break; }
            }
            if (!clients->isValid()) valid = false;
            clients->release();
            if (!valid) break;
        }
        if (!frames->isValid()) valid = false;
        frames->release();
        break;
    }
    if (!devices->isValid()) valid = false;
    devices->release();
    return valid && seen == 7;
}
