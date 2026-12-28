"""Check the unpersonalized Book One Tahoe templates before publishing."""
from pathlib import Path
import hashlib
import plistlib
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
oc = root / "EFI/OC"
guid = "7C436110-AB2A-4BBB-A880-FE41995C9F82"
wifi = "AirportItlwm-AWDL1116.kext"
bt = "BlueToolFixup-AWDL1116.kext"
touch = "VoodooI2CServices-QP114.kext"
usb_map = "USBPorts-QP114.kext"
trial_names = ("hd620", "kbli915", "kblaccel", "nvmtldriver", "nmxgpu", "nmxaccel")
debug_files = {
    "BOOT/BOOTx64.efi": "d56d0d9f76cb3f05870592c63e66be33db779a37276033f4c309de0461ca928f",
    "OC/OpenCore.efi": "5b8f26a522aaef7d55fc1aa74b793e7ded5ced343819820711ecddf1a08ff2c8",
    "OC/Drivers/OpenRuntime.efi": "515691c0478f27d49a3be7e703acbd9f90b35bb2cd34847041b969de6d0cec55",
    "OC/Drivers/OpenCanopy.efi": "419663d82e1ba8fcc073ff3b157edae640fc363670f1e207c06b886e18608abb",
}


def require(ok, reason):
    if not ok:
        raise SystemExit(reason)


def read(path):
    return plistlib.loads(path.read_bytes())


def check_tree():
    efi = root / "EFI"
    for rel, expected_hash in debug_files.items():
        require(hashlib.sha256((efi / rel).read_bytes()).hexdigest() == expected_hash,
                "Review OpenCore 1.0.7 DEBUG file " + rel)
    for path in efi.rglob("*"):
        name = path.name.lower()
        require(not path.is_symlink() and not any(t in name for t in trial_names),
                "Unexpected link or graphics trial file in EFI")
        if name.startswith("config") and name.endswith(".plist"):
            require(path == oc / "config.plist", "Remove private configuration backups from EFI")


def check(path):
    cfg = read(path)
    g = cfg["PlatformInfo"]["Generic"]
    require(g["SystemProductName"] == "MacBookPro16,2", "Unexpected model")
    require(g["ROM"] == b"" and g["SystemUUID"] == "00000000-0000-0000-0000-000000000000"
            and g["MLB"] == g["SystemSerialNumber"] == "REPLACE_WITH_YOUR_OWN",
            "Remove private identifiers before publishing")
    security = cfg["Misc"]["Security"]
    require(not any(security[k] for k in ("EnablePassword", "PasswordHash", "PasswordSalt")),
            "Remove local boot passwords before publishing")
    require(cfg["UEFI"]["Quirks"]["RequestBootVarRouting"], "Review boot variable routing")
    require(not any(name in str(cfg).lower() for name in trial_names),
            "Remove experimental display entries from both profiles")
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
        if name == wifi:
            require("0x24f38086" in info["IOKitPersonalities"]["itlwm"]["IOPCIMatch"].lower().split(),
                    "AC 8260 PCI ID missing")
            require((item["MinKernel"], item["MaxKernel"]) == ("25.0.0", "25.99.99"), "Darwin range")
    require(wifi in enabled and not {"AirportItlwm.kext", "itlwm.kext"}.intersection(enabled),
            "Expected only the selected AirportItlwm build")
    for name in ("NoTouchID.kext", "CtlnaAHCIPort.kext"):
        entries = [k for k in cfg["Kernel"]["Add"] if k["BundlePath"] == name]
        require(len(entries) == 1 and entries[0]["Enabled"] is False
                and (oc / "Kexts" / name / entries[0]["PlistPath"]).is_file(),
                "Keep one disabled entry and its bundle for rollback: " + name)
    require({bt, "IntelBluetoothFirmware.kext", usb_map, "NVMeFix.kext", touch,
             "VoodooI2C.kext", "VoodooI2CHID.kext"} <= enabled.keys(), "Driver regression")
    require(not {"IntelBTPatcher.kext", "BlueToolFixup.kext", "USBPorts-MacBookPro.kext",
                 "VoodooI2C.kext/Contents/PlugIns/VoodooI2CServices.kext"}.intersection(enabled),
            "Conflicting Bluetooth, port map or touch service")
    require({"com.zxystd.AirportItlwm", "as.acidanthera.BlueToolFixup",
             "com.alexandred.VoodooI2CServices", "com.Headsoft.USBPorts"} <= bundle_ids,
            "Unexpected wireless, touch service or port map identifier")
    expected = {"SimpleHDA": "1.0.3", "Lilu": "1.7.2", "WhateverGreen-1.7.1": "1.7.1",
                "VirtualSMC-1.3.8": "1.3.8", "SMCProcessor-1.3.8": "1.3.8",
                "SMCBatteryManager-QP114": "1.3.8", "VoodooI2CServices-QP114": "1",
                "AirportItlwm-AWDL1116": "2.4.0", "BlueToolFixup-AWDL1116": "2.7.3"}
    for stem, version in expected.items():
        name = stem + ".kext"
        require(name in enabled, "Missing " + name)
        info = read(oc / "Kexts" / name / enabled[name]["PlistPath"])
        require(info["CFBundleVersion"] == version, "Review version of " + name)
    order = list(enabled)
    require(order.index("Lilu.kext") < order.index("WhateverGreen-1.7.1.kext"),
            "Keep WhateverGreen after Lilu")
    require(order.index(touch) < order.index("VoodooI2C.kext") < order.index("VoodooI2CHID.kext"),
            "Check QP114 touch service load order")
    battery = "SMCBatteryManager-QP114.kext"
    require(order.index("VirtualSMC-1.3.8.kext") < order.index(battery)
            and enabled[battery]["Arch"] == "x86_64", "QP114 battery load order")
    for name, expected_hash in {
        battery: "df501ea54a1b5c98e8d92cb64b311daa87dd154d5c1bc22c23a10662b2f1dedf",
        touch: "c241747e37634d3c8820ec417534c2011b65ca26fe1f8da6eea3a7bc81e84eaf",
        wifi: "5c543c169f2633d2cf662403f09d167ed32bc2c8b459ef99b5976848ddf6dfb5",
        bt: "04587255f9fad4c5c854a21c4e4834a86bb70b1651ea2b7fde29282733e7f7b9",
    }.items():
        plugin = (oc / "Kexts" / name / enabled[name]["ExecutablePath"]).read_bytes()
        require(b"/Users/" not in plugin and hashlib.sha256(plugin).hexdigest() == expected_hash,
                "Review the stripped plugin " + name)
    table = "SSDT-B2ST.aml"
    require([x["Path"] for x in cfg["ACPI"]["Add"] if x["Enabled"]].count(table) == 1,
            "Missing or duplicate BAT2 table")
    aml = (oc / "ACPI" / table).read_bytes()
    require(sum(aml) % 256 == 0 and hashlib.sha256(aml).hexdigest() ==
            "97f7139a8d41b14a2b31aee96cc27d32e0fe64052d33257d1591c657b0377685", "Check SSDT-B2ST")
    patches = [x for x in cfg["ACPI"]["Patch"] if x["Enabled"]]
    renamed = [x for x in patches if b"X2ST" in x["Replace"]]
    method = bytes.fromhex("142d5f53544100a02245434f4ba0185e5e2f04504349304c5043424543305f42324253a40a1fa103a400a103a400")
    require(len(renamed) == 1 and renamed[0]["Find"] == method
            and renamed[0]["Replace"] == method.replace(b"_STA", b"X2ST")
            and renamed[0]["Count"] == 1 and renamed[0]["TableSignature"] == b"DSDT"
            and renamed[0]["TableLength"] == 163131 and renamed[0]["OemTableId"] == b"SKL-ULT\0"
            and not any(renamed[0][i] for i in ("Mask", "ReplaceMask", "Base", "Skip", "Limit")),
            "Check the exact QP114 BAT2 rename")
    for pattern in (b"_CRS", b"GPRW\x02"):
        pair = [x for x in patches if x["Find"] == pattern]
        require(len(pair) == 1 and pair[0]["TableSignature"] == b"DSDT"
                and pair[0]["Count"] == 1 and (pattern != b"GPRW\x02" or pair[0]["Replace"] == b"XPRW\x02"), "Check DSDT scope")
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
    require(flags.count("-v") == 1 and not any(f.lstrip("-").lower().startswith(
            ("nmx", "itlawdl", "kbl103", "igfxvesa")) for f in flags),
            "Review verbose logging, wireless opt-in and graphics arguments")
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
    usb = read(oc / "Kexts" / usb_map / "Contents/Info.plist")
    ports = usb["IOKitPersonalities"][g["SystemProductName"] + "-XHC"]["IOProviderMergeProperties"]["ports"]
    require(len(ports) == len({v["port"] for v in ports.values()}) == 15, "USB port count")
    for name, port in ports.items():
        require(port["port"] == port["usb-port-number"] and port["UsbConnector"] == port["usb-port-type"], name)
    require(ports["HS02"]["UsbConnector"] == ports["SS01"]["UsbConnector"] == 255,
            "Keep the Bluetooth port and SuperSpeed hub internal")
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
    xhc = [x for x in cfg["ACPI"]["Patch"] if x["Enabled"] and b"XPRW" in x["Replace"] and b"_PRW" in x["Find"]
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


check_tree()
boot = check(oc / "config.plist")
auto = check(root / "Profiles/AutoSlide.plist")
require(boot["Misc"]["Debug"]["AppleDebug"] and boot["Misc"]["Debug"]["Target"] == 65,
        "Default should retain boot logs")
boot["Misc"]["Debug"].update(AppleDebug=False, Target=3)
require(boot == auto, "Unexpected changes between profiles")
print("Both Tahoe templates passed the file and configuration checks.")
