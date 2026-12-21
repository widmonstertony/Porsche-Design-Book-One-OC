#include <cassert>
#include <vector>
#include <cstring>
#include <cstdint>
#include <cstdio>
static int live=0;
struct OSObject {
 const char *cls;
 OSObject(const char *c="x"):cls(c){}
 virtual ~OSObject(){}
 bool metaCast(const char *c){return !strcmp(c,cls);}
 void release(){delete this;--live;}
};
struct OSIterator:OSObject{
 std::vector<OSObject*> v; unsigned i=0; bool valid;
 OSIterator(std::vector<OSObject*> a,bool b):v(a),valid(b){++live;}
 OSObject* getNextObject(){return i<v.size()?v[i++]:nullptr;}
 bool isValid(){return valid;}
};
struct IOService:OSObject{
 using OSObject::OSObject;
 int idx=-1;bool clock=false,pixel=false,valid=true,inactive=false,fail=false;
 const char* getName(){return cls;}
 std::vector<OSObject*> v;
 IOService *bus=nullptr;
 bool isInactive(){return inactive;}
 IOService *copyParentEntry(int){if(!bus)return nullptr;++live;return new IOService(*bus);}
 OSIterator *getChildIterator(int){return fail?nullptr:new OSIterator(v,valid);}
 OSObject *copyProperty(const char *k){if(strstr(k,"Clock")?clock:pixel){++live;return new OSObject;}return nullptr;}
};
using IORegistryEntry=IOService;
using IOPCIDevice=IOService;
static int gIOServicePlane;
#define OSDynamicCast(t,x) dynamic_cast<t*>(x)
namespace shda {bool voodooProperty(IOService*f,const char*,uint32_t&i){i=f->idx;return f->idx>=0;}}
struct Codec {int cad=2,vendorId=0x8086,deviceId=0x280b;};
struct Slot {int cad=2;bool activated=false;};
struct VoodooHDADevice {unsigned mDeviceId=0x9d718086,mSubDeviceId=0x1147152d,mLayoutId=71;Codec *mCodecs[3]={};int mNumHDMIEngines=3; Slot mHDMIEngines[3];};
#include "guard.cpp"
int main(){
 Codec c;VoodooHDADevice d;d.mCodecs[2]=&c;
 IOService bus,hdas,gpu("IGPU"),x("AppleIntelFramebuffer"),y("AppleIntelFramebuffer"),z("AppleIntelFramebuffer"),conn("IODisplayConnect"),aux("AGPM");
 hdas.bus=&bus;bus.v={&hdas,&gpu};gpu.v={&x,&y,&z};
 x.idx=0;y.idx=1;z.idx=2;x.clock=x.pixel=true;x.v={&conn};y.v=z.v={&aux,&aux,&aux,&aux};
 int n=0;
 auto test=[&](bool want){assert((bookOneDisplayCodec(&d)&&bookOneIdlePipes(&hdas))==want);assert(!live);++n;};
 test(true);
 for(auto f:{&y,&z}){
 f->v.push_back(&conn);test(false);f->v.pop_back();test(true);
 f->clock=true;test(false);f->clock=false;f->pixel=true;test(false);f->pixel=false;
 f->valid=false;test(false);f->valid=true;f->fail=true;test(false);f->fail=false;
 f->inactive=true;test(false);f->inactive=false;test(true);}
 z.idx=1;test(false);z.idx=-1;test(false);z.idx=2;
 gpu.v.pop_back();test(false);gpu.v.push_back(&z);
 bus.valid=false;test(false);bus.valid=true;gpu.valid=false;test(false);gpu.valid=true;
 d.mLayoutId=16;test(false);d.mLayoutId=71;
 c.deviceId++;test(false);c.deviceId--;d.mSubDeviceId++;test(false);d.mSubDeviceId--;
 d.mCodecs[2]=nullptr;test(false);d.mCodecs[2]=&c;test(true);
 assert(bookOneNeverActive(&d));d.mHDMIEngines[2].activated=true;assert(!bookOneNeverActive(&d));
 d.mNumHDMIEngines=2;assert(!bookOneNeverActive(&d));
 printf("PASS: %d topology/codec cases, 3 power cases, reference balance %d\n",n,live);
}
