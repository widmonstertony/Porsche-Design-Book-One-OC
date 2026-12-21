# Porsche Design Book One · macOS Tahoe

OpenCore 1.0.7 for the Book One with Intel HD 620, Wireless-AC 8260 and
a soldered Intel 600p (PSF121C). Tested on Tahoe 26.6.2 (25G83) with MacBookPro16,2.

| Branch | Wi-Fi | Status |
| --- | --- | --- |
| [main](https://github.com/widmonstertony/Porsche-Design-Book-One-OC/tree/main) | AirportItlwm | Booted with Wi-Fi, internal speakers and microphone |
| [tahoe-itlwm](https://github.com/widmonstertony/Porsche-Design-Book-One-OC/tree/tahoe-itlwm) | itlwm 2.3.0 + HeliPort | Tahoe recovery baseline, reached the desktop |
| [ventura](https://github.com/widmonstertony/Porsche-Design-Book-One-OC/tree/ventura) | itlwm + HeliPort | Historical Ventura 13.0 snapshot |

**Intermittent boot failure remains open.** The latest logs show one restart
9 seconds after handoff, followed by a successful boot. Desktop display timing
recovered after removing `niog=2`. Login still showed occasional stalls.
Short manual sleep and wake worked on AC with an earlier configuration.
See the [test results and recovery notes](docs/Tahoe-25G83.md) and
[中文实测记录](docs/Tahoe-25G83.md#中文实测记录) before updating.

## Before booting

Public profiles use placeholders. Supply your own MLB, ROM, SystemSerialNumber
and SystemUUID under PlatformInfo → Generic. Keep a bootable copy of the original
EFI with your private identifiers. Preserve the Microsoft boot folder on dual-boot systems.

Both profiles disable NoTouchID and CtlnaAHCIPort. The tested laptop
uses NVMe storage and has no detected SATA AHCI controller. The bundles
remain available for rollback. This repository keeps OpenCore 1.0.7 RELEASE. Diagnostic
boots used DEBUG. The public SimpleHDA build uses the same patched source
in a clean build directory. This exact public combination has passed offline
checks and has yet to boot on hardware. Keep versioned bundle names intact.

## Internal audio on Tahoe

The internal speakers and microphone were tested after a restart on 26.6.2.
Both were the default devices with two channels at 48 kHz. The Realtek ALC255
uses [SimpleHDA 1.0.3](https://github.com/laobamac/SimpleHDA/releases/tag/v1.0.3)
after Lilu 1.7.2, with `-shdavd` and `layout-id` 71 (data `47000000`) at
`PciRoot(0x0)/Pci(0x1F,0x3)`. SimpleHDA is limited to Darwin 25 and the
separate AppleALC entry ends at Darwin 24. No extra HAL package was used.

- The [Book One audio patch](patches/SimpleHDA/README.md) limits polling
  of the Intel display codec when the external display paths are idle.
  Test HDMI audio after reconnecting a dock. The internal speaker and microphone
  were tested before the rebuild. Both endpoints survived the last two wakes.
- Keep `-shdavd` to select the embedded generic backend. The native path
  previously panicked in DspFuncLib during AppleHDA input initialization.
- Layout 16 caused an input/output pin conflict on this machine. With layout
  71 the active speaker uses node 27 through DAC 2 and the microphone uses
  node 18 through ADC 8. The other output on node 20 has no independent DAC
  route. The headphone jack and external microphone still need testing.
- If audio blocks startup, disable SimpleHDA in a personalized offline copy
  of config.plist. Removing only `-shdavd` would select the native path again.

## Graphics and reliability

The internal panel ran at 3200 × 1800 with Metal 3. The tested setup uses
WhateverGreen 1.7.1, `disable-telemetry-load` and a framebuffer 0 limit for
`force-online`. It omits `rps-control`. VirtualSMC, SMCProcessor and
SMCBatteryManager are all 1.3.8.

The panel reported 260–261 ms for power-on after setting
`framebuffer-camellia` to zero. The short VBlank warning may recur.
Connector 0 flags `98010000` retain display audio power. A separate
`niog=2` test eliminated the warning but introduced repeated CoreVideo
timestamp reversals, so both templates omit it.

## Native Wi-Fi on main

The [Eric-AirportItlwm
Fix31 Tahoe Release](https://github.com/Ersiter/Eric-AirportItlwm/releases/tag/FIX31-20261109)
bundle is named AirportItlwm.kext here. Its PCI table includes 0x24f38086.
The archive SHA-256 is `741171027ad07d03c5c745d93c9251ef129ffdb295d10de20285e9bd24b266f9`.
Upstream [source at ff82f3e](https://github.com/Ersiter/Eric-AirportItlwm/tree/ff82f3e).

- AirportItlwm is limited to Darwin 25. Only one Wi-Fi driver is enabled.
  Leave the system IO80211 and Skywalk components intact. No wireless root patch
  is required for this profile. The built-in Wi-Fi interface was the default
  network route on the tested boot.
- After starting macOS, join a known network in System Settings → Wi-Fi. Check
  transfer, reconnect, shutdown and cold boot before testing the dock.
  HeliPort is only used for the fallback. AirDrop, Handoff, Instant Hotspot
  and Universal Clipboard are unverified on this card and build.
- Keep the original configuration available offline. If startup or association
  fails, restore your personalized itlwm configuration using the recovery EFI
  or Windows. The itlwm bundle is still present. Restore HeliPort at login.

## Boot and power

- Both templates let OpenCore choose an available slide. The default keeps
  verbose boot and file logging. The picker waits for manual selection.
  `Profiles/AutoSlide.plist` now differs only by disabling AppleDebug and file
  logging. This alternative has only been checked offline.
- The tested firmware reports no MAT. The template disables
  `SyncRuntimePermissions` and keeps the ExitBootServices retry enabled.
  [Early resets](docs/Tahoe-25G83.md#startup) have occurred with and without it.
- Native XCPM is active with CPUFriend and its provider disabled. Keep
  `forceRenderStandby=0` on this unit given its history of NVMe link loss.
  [Power samples](docs/Tahoe-25G83.md#power-and-display-timing) still show
  elevated draw with an active desktop. Fan speed was unavailable.
  No power limit or automatic sleep timer is installed by this repository.
- XHC wake is scoped to the QP114 DSDT. The IOHID termination workaround
  targets Darwin 25.6.0 only. Review both before changing firmware or OS.
- The AC 8260 uses IntelBluetoothFirmware 2.5.0 and BlueToolFixup 2.7.2.
  `-btlfxboardid` is enabled. IntelBTPatcher stays disabled after an earlier panic. The XHC map exposes
  15 ports with Tahoe port properties.
- The 600p retains NVMeFix and zero ps-max-latency-us. The experimental
  shutdown SSDT, paired _PTS rename and FadtEnableReset stay off.
  No experimental Thunderbolt SSDT is loaded.
- SecureBootModel is disabled and
  csr-active-config is 03000000. Review these settings before reuse.

## Checks

Run `python3 scripts/check.py /path/to/ocvalidate` using the OpenCore 1.0.7
utility on the public templates before personalization. This checks file references,
the USB map, audio layout and backend, driver versions, graphics settings and
the profile differences. Boot testing is separate.
