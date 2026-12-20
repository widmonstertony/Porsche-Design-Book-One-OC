# Porsche Design Book One · macOS Tahoe

OpenCore 1.0.7 for the Book One with Intel HD 620, Wireless-AC 8260 and
a soldered Intel 600p (PSF121C). Target: Tahoe 26.6.2 (25G83), MacBookPro16,2.

| Branch | Wi-Fi | Status |
| --- | --- | --- |
| [main](https://github.com/widmonstertony/Porsche-Design-Book-One-OC/tree/main) | Native Wi-Fi trial | Boot and association pending |
| [tahoe-itlwm](https://github.com/widmonstertony/Porsche-Design-Book-One-OC/tree/tahoe-itlwm) | itlwm 2.3.0 + HeliPort | Tahoe recovery baseline, reached the desktop |
| [ventura](https://github.com/widmonstertony/Porsche-Design-Book-One-OC/tree/ventura) | itlwm + HeliPort | Historical Ventura 13.0 snapshot |

## Before booting

Public profiles use placeholders. Supply your own MLB, ROM, SystemSerialNumber
and SystemUUID under PlatformInfo → Generic. Keep a bootable copy of the original
EFI with your private identifiers. Preserve the Microsoft boot folder on dual-boot systems.

The baseline was reconstructed from a verified OC inventory, the USB map and the
configuration read back after the last repair. The unused AppleALC-Tahoe entry
was omitted. The current boot reached the desktop with Metal acceleration and
Bluetooth. Shutdown reliability, dock display modes and internal audio remain open.

## Native Wi-Fi trial on main

The only functional change from the recovery branch is Wi-Fi. The [Eric-AirportItlwm
Fix31 Tahoe Release](https://github.com/Ersiter/Eric-AirportItlwm/releases/tag/FIX31-20261109)
bundle is named AirportItlwm.kext here. Its PCI table includes 0x24f38086.
The archive SHA-256 is `741171027ad07d03c5c745d93c9251ef129ffdb295d10de20285e9bd24b266f9`.
Upstream [source at ff82f3e](https://github.com/Ersiter/Eric-AirportItlwm/tree/ff82f3e).

- AirportItlwm is limited to Darwin 25. Only one Wi-Fi driver is enabled.
  Leave the system IO80211 and Skywalk components intact. No wireless root patch
  or Bluetooth change is part of this trial.
- After starting macOS, join a known network in System Settings → Wi-Fi. Check
  transfer, reconnect, shutdown and cold boot before testing the dock.
  HeliPort is only used for the fallback. AirDrop, Handoff, Instant Hotspot
  and Universal Clipboard are unverified on this card and build.
- Keep the original configuration available offline. If startup or association
  fails, restore your personalized itlwm configuration using the recovery EFI
  or Windows. The itlwm bundle is still present. Restore HeliPort at login.

## Boot and power

- The default keeps the last successful boot's temporary `slide=5`, verbose output
  and file logging for comparison. A fixed slide reduces address randomization.
  The picker waits for manual selection. Select macOS and press Return.
- `Profiles/AutoSlide.plist` is a separate, untested follow-up. It removes the
  fixed slide with ProvideCustomSlide enabled and turns off AppleDebug and file
  logging. Test it separately after Wi-Fi, with your own identifiers.
- The AC 8260 uses IntelBluetoothFirmware 2.5.0 and BlueToolFixup 2.7.2.
  IntelBTPatcher stays disabled after an earlier panic. The XHC map exposes
  15 ports with Tahoe port properties.
- The 600p retains NVMeFix and zero ps-max-latency-us. The experimental
  shutdown SSDT, paired _PTS rename and FadtEnableReset stay off.
  No experimental Thunderbolt SSDT is loaded.
- AppleALC is limited to Darwin 24 and earlier. This EFI does not provide a
  verified Tahoe internal audio solution. SecureBootModel is disabled and
  csr-active-config is 03000000. Review these settings before reuse.

## Checks

Run `python3 scripts/check.py /path/to/ocvalidate` using the OpenCore 1.0.7
utility on the public templates before personalization. This checks file references,
USB mapping, driver selection and the profile differences. Boot testing is separate.
