"""Check the unpersonalized Book One Tahoe templates before publishing."""
from pathlib import Path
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
    enabled = set()
    for item in cfg["Kernel"]["Add"]:
        if not item["Enabled"]:
            continue
        name = item["BundlePath"]
        require(name not in enabled, "Duplicate " + name)
        enabled.add(name)
        bundle = oc / "Kexts" / name
        info = read(bundle / item["PlistPath"])
        if item["ExecutablePath"]:
            binary = bundle / item["ExecutablePath"]
            require(binary.is_file() and binary.name == info["CFBundleExecutable"], name)
        if name == "AirportItlwm.kext":
            require("0x24f38086" in info["IOKitPersonalities"]["itlwm"]["IOPCIMatch"].lower().split(),
                    "AC 8260 PCI ID missing")
            require((item["MinKernel"], item["MaxKernel"]) == ("25.0.0", "25.99.99"), "Darwin range")
    require("AirportItlwm.kext" in enabled and "itlwm.kext" not in enabled, "Expected native Wi-Fi only")
    require({"BlueToolFixup.kext", "IntelBluetoothFirmware.kext", "USBPorts-MacBookPro.kext",
             "NVMeFix.kext"} <= enabled and "IntelBTPatcher.kext" not in enabled, "Driver regression")
    usb = read(oc / "Kexts/USBPorts-MacBookPro.kext/Contents/Info.plist")
    ports = usb["IOKitPersonalities"][g["SystemProductName"] + "-XHC"]["IOProviderMergeProperties"]["ports"]
    require(len(ports) == len({v["port"] for v in ports.values()}) == 15, "USB port count")
    for name, port in ports.items():
        require(port["port"] == port["usb-port-number"] and port["UsbConnector"] == port["usb-port-type"], name)
    if len(sys.argv) == 2:
        subprocess.run([sys.argv[1], str(path)], check=True)
    return cfg


boot = check(oc / "config.plist")
auto = check(root / "Profiles/AutoSlide.plist")
args = boot["NVRAM"]["Add"][guid]
require(args["boot-args"].endswith(" slide=5") and boot["Booter"]["Quirks"]["ProvideCustomSlide"],
        "Review slide settings")
args["boot-args"] = args["boot-args"][:-len(" slide=5")]
boot["Misc"]["Debug"].update(AppleDebug=False, Target=3)
require(boot == auto, "Unexpected changes between profiles")
print("Both Tahoe templates passed the file and configuration checks.")
