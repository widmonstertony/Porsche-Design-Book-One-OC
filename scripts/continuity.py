"""Report local wireless prerequisites without listing nearby devices or network names."""
from pathlib import Path
import platform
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
driver = Path(__file__).resolve().parents[1] / "EFI/OC/Kexts/AirportItlwm.kext/Contents/MacOS/AirportItlwm"
if driver.is_file():
    found = b"-itlawdl\x00" in driver.read_bytes()
    print("Local repository binary contains -itlawdl string:", found)
print("The checkout may differ from the running EFI. Only a two-way file test verifies AirDrop.")
