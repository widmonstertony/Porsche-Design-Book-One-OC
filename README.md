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
