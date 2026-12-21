"""Check the unpersonalized Book One Tahoe templates before publishing."""
from pathlib import Path
import hashlib
import plistlib
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
oc = root / "EFI/OC"
guid = "7C436110-AB2A-4BBB-A880-FE41995C9F82"


def require(ok, reason):
    if not ok:
        raise SystemExit(reason)


def read(path):
    return plistlib.loads(path.read_bytes())


def check(path):
    cfg = read(path)
    g = cfg["PlatformInfo"]["Generic"]
    require(g["SystemProductName"] == "MacBookPro16,2", "Unexpected model")
    require(g["ROM"] == b"" and g["SystemUUID"] == "00000000-0000-0000-0000-000000000000"
            and g["MLB"] == g["SystemSerialNumber"] == "REPLACE_WITH_YOUR_OWN",
            "Remove private identifiers before publishing")
    for section, entries, directory in (("ACPI", "Add", "ACPI"), ("UEFI", "Drivers", "Drivers"),
                                        ("Misc", "Tools", "Tools")):
        for item in cfg[section][entries]:
            if item["Enabled"]:
                require((oc / directory / item["Path"]).is_file(), item["Path"])
    enabled = {}
    bundle_ids = set()
    for item in cfg["Kernel"]["Add"]:
        if not item["Enabled"]:
            continue
        name = item["BundlePath"]
        require(name not in enabled, "Duplicate " + name)
        enabled[name] = item
        bundle = oc / "Kexts" / name
        info = read(bundle / item["PlistPath"])
        identifier = info["CFBundleIdentifier"]
        require(identifier not in bundle_ids, "Duplicate enabled identifier " + identifier)
        bundle_ids.add(identifier)
        if item["ExecutablePath"]:
            binary = bundle / item["ExecutablePath"]
            require(binary.is_file() and binary.stat().st_size > 0
                    and binary.name == info["CFBundleExecutable"], name)
        if name == "AirportItlwm.kext":
            require("0x24f38086" in info["IOKitPersonalities"]["itlwm"]["IOPCIMatch"].lower().split(),
                    "AC 8260 PCI ID missing")
            require((item["MinKernel"], item["MaxKernel"]) == ("25.0.0", "25.99.99"), "Darwin range")
    require("AirportItlwm.kext" in enabled and "itlwm.kext" not in enabled, "Expected native Wi-Fi only")
    for name in ("NoTouchID.kext", "CtlnaAHCIPort.kext"):
        entries = [k for k in cfg["Kernel"]["Add"] if k["BundlePath"] == name]
        require(len(entries) == 1 and entries[0]["Enabled"] is False
                and (oc / "Kexts" / name / entries[0]["PlistPath"]).is_file(),
                "Keep one disabled entry and its bundle for rollback: " + name)
    require({"BlueToolFixup.kext", "IntelBluetoothFirmware.kext", "USBPorts-MacBookPro.kext",
             "NVMeFix.kext"} <= enabled.keys() and "IntelBTPatcher.kext" not in enabled, "Driver regression")
    expected = {"SimpleHDA": "1.0.3", "Lilu": "1.7.2", "WhateverGreen-1.7.1": "1.7.1",
                "VirtualSMC-1.3.8": "1.3.8", "SMCProcessor-1.3.8": "1.3.8",
                "SMCBatteryManager-1.3.8": "1.3.8"}
    for stem, version in expected.items():
        name = stem + ".kext"
        require(name in enabled, "Missing " + name)
        info = read(oc / "Kexts" / name / enabled[name]["PlistPath"])
        require(info["CFBundleVersion"] == version, "Review version of " + name)
    order = list(enabled)
    hda = enabled["SimpleHDA.kext"]
    require(order.index("Lilu.kext") < order.index("SimpleHDA.kext")
            and (hda["MinKernel"], hda["MaxKernel"]) == ("25.0.0", "25.99.99"),
            "Check SimpleHDA load order and Darwin range")
    require(enabled["AppleALC.kext"]["MaxKernel"] == "24.99.99"
            and not {"AppleALC-Tahoe.kext", "VoodooHDA.kext"}.intersection(enabled),
            "Conflicting audio drivers on Tahoe")
    props = cfg["DeviceProperties"]["Add"]
    audio = props["PciRoot(0x0)/Pci(0x1F,0x3)"]
    flags = cfg["NVRAM"]["Add"][guid]["boot-args"].split()
    require([arg for arg in flags if arg.startswith("forceRenderStandby=")] == ["forceRenderStandby=0"],
            "Review the render standby workaround before changing it")
    require(flags.count("-shdavd") == 1 and "-shdaoff" not in flags
            and not any(f.startswith(("alcid=", "shdaid=")) for f in flags)
            and "alc-layout-id" not in audio and audio.get("layout-id") == (71).to_bytes(4, "little"),
            "Use the generic backend and ALC255 layout 71")
    gpu = props["PciRoot(0x0)/Pci(0x2,0x0)"]
    require(gpu.get("disable-telemetry-load") == bytes([1, 0, 0, 0])
            and gpu.get("force-online-framebuffers") == bytes(8) and "rps-control" not in gpu,
            "Review HD 620 changes")
    usb = read(oc / "Kexts/USBPorts-MacBookPro.kext/Contents/Info.plist")
    ports = usb["IOKitPersonalities"][g["SystemProductName"] + "-XHC"]["IOProviderMergeProperties"]["ports"]
    require(len(ports) == len({v["port"] for v in ports.values()}) == 15, "USB port count")
    for name, port in ports.items():
        require(port["port"] == port["usb-port-number"] and port["UsbConnector"] == port["usb-port-type"], name)
    require(ports["HS02"]["UsbConnector"] == 255, "Internal Bluetooth port")
    require(gpu.get("framebuffer-con0-enable") == bytes.fromhex("01000000")
            and gpu.get("framebuffer-con0-flags") == bytes.fromhex("98010000")
            and gpu.get("framebuffer-camellia") == bytes(4), "Panel and display audio")
    require("-btlfxboardid" in flags and not any(f.startswith(("niog=", "slide=")) for f in flags),
            "Review Bluetooth, display and slide arguments")
    require(not {"CPUFriend.kext", "CPUFriendDataProvider.kext"}.intersection(enabled),
            "Keep native power management")
    q = cfg["Booter"]["Quirks"]
    require(q["ProvideCustomSlide"] and not q["ProvideMaxSlide"] and q["ForceExitBootServices"]
            and q["EnableWriteUnprotector"] and q["SetupVirtualMap"]
            and not q["RebuildAppleMemoryMap"] and not q["SyncRuntimePermissions"],
            "Review boot quirks against this firmware")
    xhc = [x for x in cfg["ACPI"]["Patch"] if x["Enabled"] and b"XPRW" in x["Replace"]
           and x["TableSignature"] == b"DSDT"]
    require(len(xhc) == 1 and xhc[0]["Count"] == 1 and xhc[0]["OemTableId"] == b"SKL-ULT\0"
            and xhc[0]["TableLength"] == 163131 and b"_PRW" in xhc[0]["Find"]
            and xhc[0]["Find"].replace(b"GPRW", b"XPRW") == xhc[0]["Replace"], "Check XHC wake scope")
    hid = [x for x in cfg["Kernel"]["Patch"] if x["Enabled"]
           and x["Identifier"] == "com.apple.iokit.IOHIDFamily"]
    require(len(hid) == 1 and hid[0]["MinKernel"] == hid[0]["MaxKernel"] == "25.6.0"
            and "didTerminate" in hid[0]["Base"] and hid[0]["Count"] == 1
            and len(hid[0]["Find"]) == len(hid[0]["ReplaceMask"]) == hid[0]["Limit"] == 112,
            "Check IOHID patch scope")
    binary = (oc / "Kexts/SimpleHDA.kext/Contents/MacOS/SimpleHDA").read_bytes()
    require(b"BookOneDisplayAudioGuard" in binary and b"/Users/" not in binary
            and hashlib.sha256(binary).hexdigest() ==
            "8eb90b45b2b76ceeda84e5b4d5a75034837b17807e51fca56f356a8f778b3544",
            "Review local audio rebuild")
    if len(sys.argv) == 2:
        subprocess.run([sys.argv[1], str(path)], check=True)
    return cfg


boot = check(oc / "config.plist")
auto = check(root / "Profiles/AutoSlide.plist")
require(boot["Misc"]["Debug"]["AppleDebug"] and boot["Misc"]["Debug"]["Target"] == 65,
        "Default should retain boot logs")
boot["Misc"]["Debug"].update(AppleDebug=False, Target=3)
require(boot == auto, "Unexpected changes between profiles")
print("Both Tahoe templates passed the file and configuration checks.")
