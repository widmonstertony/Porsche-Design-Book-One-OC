"""Report local wireless prerequisites without listing nearby devices or network names."""
from pathlib import Path
import platform
import plistlib
import subprocess
import sys


def query(command):
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return result.stdout if result.returncode == 0 else None


if platform.system() != "Darwin":
    sys.exit("Run on the Mac you want to check.")
print("macOS", platform.mac_ver()[0], "Darwin", platform.release())
interfaces = query(["/sbin/ifconfig", "-l"])
for name in ("awdl0", "llw0"):
    print(name, "unknown" if interfaces is None else "present" if name in interfaces.split() else "absent")
args = query(["/usr/sbin/sysctl", "-n", "kern.bootargs"])
print("-itlawdl", "unknown" if args is None else "present" if "-itlawdl" in args.split() else "absent")
loaded = query(["/usr/bin/kmutil", "showloaded"])
for bundle in ("com.zxystd.AirportItlwm", "com.zxystd.itlwm", "as.acidanthera.BlueToolFixup",
               "com.zxystd.IntelBluetoothFirmware"):
    print(bundle, "unknown" if loaded is None else "loaded" if bundle in loaded.split() else "not listed")
oc = Path(__file__).resolve().parents[1] / "EFI/OC"
cfg = plistlib.loads((oc / "config.plist").read_bytes())
selected = [k["BundlePath"] for k in cfg["Kernel"]["Add"] if k["Enabled"] and
            k["BundlePath"] in ("AirportItlwm-AWDL1116.kext", "AirportItlwm.kext")]
if len(selected) == 1:
    driver = oc / "Kexts" / selected[0] / "Contents/MacOS/AirportItlwm"
    print("Repository Wi-Fi driver", selected[0])
    print("Repository driver contains -itlawdl string",
          b"-itlawdl\x00" in driver.read_bytes() if driver.is_file() else "missing executable")
else:
    print("Could not identify a single enabled AirportItlwm build in the checkout.")
flags = cfg["NVRAM"]["Add"]["7C436110-AB2A-4BBB-A880-FE41995C9F82"]["boot-args"].split()
print("Repository boot arguments include -itlawdl", "-itlawdl" in flags)
print("The checkout may differ from the running EFI. Only a two-way file test verifies AirDrop.")
