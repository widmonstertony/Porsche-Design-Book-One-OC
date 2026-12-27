# Porsche Design Book One · macOS Tahoe

[中文说明](#zh) · [English guide](#en) · [26.7.4 实测 / Tests](docs/Tahoe-25G429.md) · [26.6.2](docs/Tahoe-25G83.md)

**[HD 620 实验后黑屏或重启 → 恢复指南](docs/hd620-recovery.md#zh)**　先用 Windows 或独立安装 U 盘恢复本机 EFI。直接注入两项驱动已失败。新版实验的 EFI 只添加四个参数，驱动交给 macOS 审批。恢复 EFI 不会卸载 `/Library/Extensions` 中的驱动，若仍无法启动，请看[系统恢复](docs/hd620-recovery.md#system)。

**[Black screen or boot loop after the HD 620 experiment → Recovery guide](docs/hd620-recovery.md#en)**
Restore the local EFI from Windows or an independent installer USB first. Direct injection of both drivers failed. The revised trial adds four boot arguments to the EFI and submits the drivers to macOS for approval. EFI rollback leaves the drivers in `/Library/Extensions`. If startup still fails, follow [system recovery](docs/hd620-recovery.md#system).

![Book One · OpenCanopy background / 启动菜单背景](docs/BookOne.png)

<a id="zh"></a>
## 中文说明

这套 OpenCore 1.0.7 配置用于 Porsche Design Book One。实测机器搭载 i7-7500U、HD 620、16 GB 内存、Intel AC 8260 和焊接的 Intel 600p，固件 PSF121C。当前实测系统为 **Tahoe 26.7.4（25G429）**，机型为 MacBookPro16,2。

**开机偶发重启仍未解决。** 请先准备可单独启动的恢复介质。主线采用 RELEASE 版 OpenCore，诊断机使用 DEBUG 版。仓库的音频驱动由同一份补丁源码重新编译，公开组合已通过离线检查，尚未整套上机验证。

### Book One 启动背景

银色车顶轮廓与 BOOK ONE 字标位于屏幕上方，中部留给启动卷。预览图仅展示背景。本机引导日志显示 OpenCanopy 使用 GoldenGate，内屏为 3200 × 1800，UIScale 为 2。这款非官方主题只改变选盘界面，保留固件画面、系统启动标志和原有图标。

现有 GoldenGate 用户只需把 [Background.icns](EFI/OC/Resources/Image/Acidanthera/GoldenGate/Background.icns) 放到 EFI 分区的 `EFI/OC/Resources/Image/Acidanthera/GoldenGate/`，无需替换个人配置。如已有同名文件请先单独保存。移除该文件或还原先前版本即可撤销。其他主题不自动使用该图。OpenCanopy 将背景居中显示，低分辨率下可能裁切。

文件由 OpenCore 1.0.7 的 `icnspack` 打包。运行 `python3 scripts/check_background.py` 可核对 1600 × 900 和 3200 × 1800 两层 PNG 的尺寸、校验和及预览。已完成离线检查，尚未实机确认显示效果。

### 选择分支和准备启动

| 分支 | 用途 |
| --- | --- |
| [main](https://github.com/widmonstertony/Porsche-Design-Book-One-OC/tree/main) | 维护 Tahoe，使用系统 Wi-Fi 菜单，内置扬声器和麦克风已有实测记录 |
| [tahoe-itlwm](https://github.com/widmonstertony/Porsche-Design-Book-One-OC/tree/tahoe-itlwm) | 无线回退方案，使用 itlwm 2.3.0 和 HeliPort |
| [ventura](https://github.com/widmonstertony/Porsche-Design-Book-One-OC/tree/ventura) | Ventura 13.0 历史存档，不用于启动 Tahoe |

1. 先在未个性化的仓库根目录运行下方校验命令。版本号是部分驱动文件名的一部分，请保持目录名和加载顺序。
2. 在自己的副本中填写 `PlatformInfo → Generic` 下的 MLB、ROM、SystemSerialNumber 和 SystemUUID。仓库只提供占位符。不要上传个人配置、原始引导日志或无线诊断包。
3. 将配套的 `EFI/BOOT` 和 `EFI/OC` 放在独立启动介质上，保留原 EFI 和双系统的 `EFI/Microsoft`。默认菜单等待手动选择。两个模板都保留内核地址随机化，AutoSlide 只调整日志。
4. 如遇黑屏或反复重启，先用原有介质启动，恢复配套的 BOOT 和 OC。不要只替换单个 OpenCore 文件。此机关闭了 SecureBootModel，SIP 配置为 `03000000`，使用前请评估。

### 功能和限制

| 项目 | 实测情况和排查方法 |
| --- | --- |
| 双电池 | [QP114 双电池识别和回退](docs/Tahoe-25G429.md#zh)。接电时 BAT1、BAT2 均已识别，菜单栏合计、续航和离电切换待测。 |
| 显示与亮度 | 内屏 3200 × 1800，Metal 3 和亮度调节可用。移除 `niog=2` 后，稳定桌面两次共 725 个回调间隔没有时间倒退或达到 50 ms 的卡顿。登录高负载仍会超时。 |
| 音频 | Realtek ALC255 采用 SimpleHDA 1.0.3、布局 71 和 `-shdavd`。此前原生后端在 DspFuncLib 崩溃。无声时先核对默认输出和麦克风，保留该参数。耳机切换及扩展坞音频仍待确认。 |
| 触控、睡眠与蓝牙 | 短时接电睡眠曾能唤醒，唤醒后枚举到两个多点触控设备，蓝牙恢复扫描。长睡眠、电池、合盖、外设重连和新配置唤醒尚未完整验证。 |
| 雷电和外屏 | Razer 雷电 4 扩展坞曾分别识别显示器和键鼠。原生分辨率、刷新率、热插拔及唤醒后同时可用仍待验证。 |
| 开机与关机 | 旧记录中曾在交接后约 9 秒重新引导。失败与成功都出现过 slide=2。末行 EXITBS:START 不能定位故障。已有 HID 关机补丁，未解决所有启动问题。 |
| 风扇和功耗 | 已启用原生 XCPM。窗口可见时约 10.5 W，静态遮挡时曾降至 2.83 W。熄屏期间也出现照片分析反复编译失败。无法读取风扇转速。保留睿频和 NVMe 保护。 |

### AirDrop、接力和通用剪贴板

- 当前 [Fix31 版本说明](https://github.com/Ersiter/Eric-AirportItlwm/blob/FIX31-20261109/README.md) 未提供 AWDL。实测系统 Wi-Fi 正常，蓝牙开启，未出现 `awdl0` 或 `llw0`。**只升级 macOS 或给 Fix31 添加参数并不能启用 AirDrop。**
- [上游测试版](https://github.com/Ersiter/Eric-AirportItlwm/releases/tag/test-20261116) 含 AC 8260 的 PCI ID。仅在独立 EFI 测试时，配对使用其中的 AirportItlwm 和 BlueToolFixup 2.7.3，保留 Lilu 在前，加入 `-itlawdl`。主线未打包这套 DEBUG 驱动。不得同时启用 itlwm。测试失败就恢复原配套驱动及启动参数。
- 接口出现只是第一步。先确认普通 Wi-Fi、蓝牙和联网稳定，再测试相邻设备双向传文件并核对内容。接力可通过 Safari 页面续接验证，通用剪贴板可用无敏感内容的短文本双向验证。即时热点要单独测试自动发现和连接。这三项在本机仍待确认。

### 升级与自检

本机已启动 Tahoe 26.7.4（25G429），IOHIDFamily 的目标字节匹配，启动日志确认替换一次。诊断机使用实验无线驱动，因开机异常移除了 `-itlawdl`。主线继续使用 Fix31。照片分析仍会触发 Metal 编译错误和高温，详见[实测与限制](docs/Tahoe-25G429.md#zh)。

```sh
python3 scripts/check.py /path/to/ocvalidate
python3 scripts/continuity.py
python3 scripts/check_hid.py
python3 scripts/boot_history.py /path/to/saved/logs
```

第一条检查公开模板，使用 OpenCore 1.0.7 对应的工具。第二条只报告本机无线接口、参数和驱动状态。第三条默认检查运行系统所在卷的 Intel 启动内核集合，可传入目标版本的 BootKernelExtensions.kc 路径。最后一条比较已保存的启动日志。以上检查不写入 EFI，也不触发重启。

---

<a id="en"></a>
## English guide

OpenCore 1.0.7 for the Book One with a Core i7-7500U, 16 GB RAM, HD 620, Wireless-AC 8260 and
a soldered Intel 600p (PSF121C). Diagnostic machine tested on Tahoe 26.7.4 (25G429) with MacBookPro16,2.

| Branch | Wi-Fi | Status |
| --- | --- | --- |
| [main](https://github.com/widmonstertony/Porsche-Design-Book-One-OC/tree/main) | AirportItlwm | Booted with Wi-Fi, internal speakers and microphone |
| [tahoe-itlwm](https://github.com/widmonstertony/Porsche-Design-Book-One-OC/tree/tahoe-itlwm) | itlwm 2.3.0 + HeliPort | Tahoe recovery baseline, reached the desktop |
| [ventura](https://github.com/widmonstertony/Porsche-Design-Book-One-OC/tree/ventura) | itlwm + HeliPort | Historical Ventura 13.0 snapshot |

**Intermittent boot failure remains open.** Earlier logs show one restart
9 seconds after handoff, followed by a successful boot. Desktop display timing
recovered after removing `niog=2`. Login still showed occasional stalls.
Short manual sleep and wake worked on AC with an earlier configuration.
See the [test results and recovery notes](docs/Tahoe-25G83.md) and
[中文实测记录](docs/Tahoe-25G83.md#中文实测记录) before updating.

### Book One picker artwork

The [preview](docs/BookOne.png) shows the background alone. The silver roofline sits above the boot volumes. This unofficial artwork changes only the OpenCanopy picker. The firmware splash, OS boot logo and volume icons stay intact.

The Book One boot log reports GoldenGate at 3200 × 1800 with UIScale 2. Existing GoldenGate users can copy just [Background.icns](EFI/OC/Resources/Image/Acidanthera/GoldenGate/Background.icns) into `EFI/OC/Resources/Image/Acidanthera/GoldenGate/` on the EFI partition. Keep any existing background for rollback. Remove the added file or restore the old one to revert. Other variants use their own folders. OpenCanopy centers the image and may crop it at lower resolutions.

Packed with OpenCore 1.0.7 `icnspack`. Run `python3 scripts/check_background.py` to validate the 1600 × 900 and 3200 × 1800 records, PNG checksums and preview. The artwork has passed offline checks. Its appearance at boot is still unconfirmed.

### Before booting

Public profiles use placeholders. Supply your own MLB, ROM, SystemSerialNumber
and SystemUUID under PlatformInfo → Generic. Keep a bootable copy of the original
EFI with your private identifiers. Preserve the Microsoft boot folder on dual-boot systems.

Both profiles disable NoTouchID and CtlnaAHCIPort. The tested laptop
uses NVMe storage and has no detected SATA AHCI controller. The bundles
remain available for rollback. This repository keeps OpenCore 1.0.7 RELEASE. Diagnostic
boots used DEBUG. The public SimpleHDA build uses the same patched source
in a clean build directory. This exact public combination has passed offline
checks and has yet to boot on hardware. Keep versioned bundle names intact.

### Internal audio on Tahoe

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

### Graphics and reliability

The internal panel ran at 3200 × 1800 with Metal 3. The tested setup uses
WhateverGreen 1.7.1, `disable-telemetry-load` and a framebuffer 0 limit for
`force-online`. It omits `rps-control`. VirtualSMC, SMCProcessor and
SMCBatteryManager are based on 1.3.8. The QP114 battery plugin includes a polling fix.
[Both battery slots were detected on AC](docs/Tahoe-25G429.md#en). Combined menu-bar reporting,
battery runtime and unplugging still need testing.

The panel reported 260–261 ms for power-on after setting
`framebuffer-camellia` to zero. The short VBlank warning may recur.
Connector 0 flags `98010000` retain display audio power. A separate
`niog=2` test eliminated the warning but introduced repeated CoreVideo
timestamp reversals, so both templates omit it.

### Native Wi-Fi on main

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
  HeliPort is only used for the fallback. AirDrop is unavailable on Fix31.
  Handoff, Instant Hotspot and Universal Clipboard remain unverified.
- Keep the original configuration available offline. If startup or association
  fails, restore your personalized itlwm configuration using the recovery EFI
  or Windows. The itlwm bundle is still present. Restore HeliPort at login.

### AirDrop and Continuity

[Fix31](https://github.com/Ersiter/Eric-AirportItlwm/blob/FIX31-20261109/README.md)
does not implement AWDL. On this laptop, Wi-Fi was active and Bluetooth was on
while both `awdl0` and `llw0` were absent. Updating macOS alone cannot add the
missing driver support. The newer [upstream development branch](https://github.com/Ersiter/Eric-AirportItlwm#continuity)
describes experimental AWDL for the iwm family, which includes the AC 8260.

For an isolated USB test, the [November 16 Tahoe DEBUG package](https://github.com/Ersiter/Eric-AirportItlwm/releases/tag/test-20261116)
pairs AirportItlwm with BlueToolFixup 2.7.3. Its archive SHA-256 is
`4b6bfec5dfbdf8afa854a18b48b8b2dd912284fbea35874da00cc13bffbd881a`.
The package includes the 8260 PCI ID. No successful transfer has been verified
on this machine. The experimental binaries are excluded from the main EFI.

1. Keep a separate personalized bootable EFI. In the test copy only, replace
   both bundles with the matched pair. Load Lilu before BlueToolFixup, keep
   itlwm disabled and add `-itlawdl` to the test boot arguments.
2. Check ordinary Wi-Fi, Bluetooth and the default route. Run
   `python3 scripts/continuity.py` from the checkout. It reports local
   interface names, the AWDL argument and relevant loaded drivers without
   listing nearby devices. The checkout's binary may differ from the running one.
3. With a consenting nearby peer, send a small file each way and compare its
   contents. Device discovery alone does not demonstrate a successful transfer.
   For Handoff, resume a Safari page. For Universal Clipboard, copy harmless
   text both ways. Test Instant Hotspot discovery and connection separately.
4. If the test disrupts connectivity or startup, select the known bootable
   EFI. Restore the original driver pair and boot arguments together.
   Keep wireless reports private because they may contain network identifiers.

### Update planning and recovery

Tahoe 26.7.4 (25G429) reached the desktop. The Intel kernel collection matched
the IOHIDFamily patch and OpenCore reported one replacement. The diagnostic
machine used experimental wireless drivers with `-itlawdl` removed after boot
trouble. Main keeps Fix31. See the [25G429 notes](docs/Tahoe-25G429.md#en)
for the unresolved Metal compilation and thermal issues.

The Razer Thunderbolt 4 dock has driven a display and USB input devices in
prior tests. Confirm resolution, refresh rate, hot-plug and simultaneous
operation after wake. For an early restart, record whether the dock was
connected and compare adjacent OpenCore logs. A final `EXITBS:START` line
also occurs during successful boots. Check panic evidence separately.

### Boot and power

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

### Checks

Run `python3 scripts/check.py /path/to/ocvalidate` using the OpenCore 1.0.7
utility on the public templates before personalization. This checks file references,
the USB map, audio layout and backend, driver versions, graphics settings and
the profile differences. Boot testing is separate.

- `python3 scripts/check_hid.py` compares the tested 112-byte masked pattern
  at the IOHIDFamily symbol with the current Intel BootKernelExtensions.kc.
  Supply a different collection path as the first argument for offline checks.
  Matches were confirmed on 25G83 and 25G429. Check the replacement count in the boot log too.
- `python3 scripts/boot_history.py /path/to/saved/logs` prints a table of
  handoff times, slides and intervals between attempts without rebooting.
  A short interval is a reason to investigate, not a diagnosis.
- For fan noise, compare the same workload with and without active rendering.
  The desktop measured about 10.5 W with the app visible. A static cover
  previously measured 2.83 W. The display-off interval also included repeated
  Metal compilation errors from Photos analysis. No fan RPM sensor was available.
