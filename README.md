# Porsche Design Book One · macOS Tahoe

[中文说明](#zh) · [English guide](#en) · [26.7.4 实测 / Tests](docs/Tahoe-25G429.md) · [26.6.2](docs/Tahoe-25G83.md)

**Tahoe 26.7.4 · 25G429 · OpenCore 1.0.7 DEBUG · Intel HD 620**

主线使用 Apple 原生 Kaby Lake 图形加速。HD620Kit 接管实验已结束。启动偶发重启、照片分析编译错误和长睡眠仍需排查。先在独立启动盘上填写自己的机型标识并验证。**[旧实验恢复](#recover-zh)**

Main uses Apple's Kaby Lake graphics driver. The HD620Kit takeover trial has ended. Intermittent restarts, Photos shader compilation failures and long sleep remain open issues. Personalize and test the EFI on independent boot media first. **[Recover from a previous trial](#recover-en)**

![Book One · OpenCanopy background / 启动菜单背景](docs/BookOne.png)

<a id="zh"></a>
## 中文说明

这套 OpenCore 1.0.7 配置用于 Porsche Design Book One。实测机器搭载 i7-7500U、HD 620、16 GB 内存、Intel AC 8260 和焊接的 Intel 600p，固件 PSF121C。当前实测系统为 **Tahoe 26.7.4（25G429）**，机型为 MacBookPro16,2。

主线根据这台机器的日用 EFI 整理。公开模板去除了个人标识、引导日志和本机恢复文件。实机记录来自不同阶段，公开组合仍需独立启动验证。

### 本次同步

| 组件 | 当前配置 | 注意事项 |
| --- | --- | --- |
| 引导 | OpenCore 1.0.7 DEBUG，`RequestBootVarRouting` 已开启，保留详细启动和文件日志 | 菜单等待手动选择。发布日志前请清除设备标识。 |
| 显卡 | Lilu 1.7.2、WhateverGreen 1.7.1 和系统自带的 `AppleIntelKBLGraphicsMTLDriver` | 无 HD620Lilu、KBLI915、KBLAccel、NVMTLDriver 或 `nmx*` 接管参数。无需安装额外的图形插件。 |
| 输入与 USB | `VoodooI2CServices-QP114.kext` 处理设备断开，`USBPorts-QP114.kext` 将内置集线器 SS01 标记为内置类型 255 | 保留 15 个 USB 端口及 USB 唤醒。不要重复启用 VoodooI2C 内的同名服务或旧端口图。 |
| 电池 | QP114 专用 SMCBatteryManager 保留双槽轮询，并在电流未知时按实际间隔估算 | 切换供电或唤醒后，首次采样可能显示 0。插件不能修复电芯故障。 |
| 无线 | AirportItlwm 2.4.0 和 BlueToolFixup 2.7.3 使用 [AWDL1116 测试包](https://github.com/Ersiter/Eric-AirportItlwm/releases/tag/test-20261116) | 没有启用 `-itlawdl`。系统 Wi-Fi 菜单可用，AirDrop 尚未验证。 |

### Book One 启动背景

银色车顶轮廓与 BOOK ONE 字标位于屏幕上方，中部留给启动卷。预览图仅展示背景。本机引导日志显示 OpenCanopy 使用 GoldenGate，内屏为 3200 × 1800，UIScale 为 2。这款非官方主题只改变选盘界面，保留固件画面、系统启动标志和原有图标。

现有 GoldenGate 用户只需把 [Background.icns](EFI/OC/Resources/Image/Acidanthera/GoldenGate/Background.icns) 放到 EFI 分区的 `EFI/OC/Resources/Image/Acidanthera/GoldenGate/`，无需替换个人配置。如已有同名文件请先单独保存。移除该文件或还原先前版本即可撤销。其他主题不自动使用该图。OpenCanopy 将背景居中显示，低分辨率下可能裁切。

文件由 OpenCore 1.0.7 的 `icnspack` 打包。运行 `python3 scripts/check_background.py` 可核对 1600 × 900 和 3200 × 1800 两层 PNG 的尺寸、校验和及预览。已完成离线检查，尚未实机确认显示效果。

### 选择分支和准备启动

| 分支 | 用途 |
| --- | --- |
| [main](https://github.com/widmonstertony/Porsche-Design-Book-One-OC/tree/main) | Tahoe 26.7.4 日用配置，保留 Apple 显卡加速和系统 Wi-Fi 菜单 |
| [原 Fix31 快照](https://github.com/widmonstertony/Porsche-Design-Book-One-OC/tree/e9aaddd6513e165b0ca68b88a93d60d588aa249c) | 曾发布的 OpenCore RELEASE + Fix31 组合，供核对旧配置或无线回退 |
| [tahoe-itlwm](https://github.com/widmonstertony/Porsche-Design-Book-One-OC/tree/tahoe-itlwm) | 无线回退方案，使用 itlwm 2.3.0 和 HeliPort |
| [ventura](https://github.com/widmonstertony/Porsche-Design-Book-One-OC/tree/ventura) | Ventura 13.0 历史存档，不用于启动 Tahoe |

1. 先在未个性化的仓库根目录运行下方校验命令。版本号是部分驱动文件名的一部分，请保持目录名和加载顺序。
2. 在自己的副本中填写 `PlatformInfo → Generic` 下的 MLB、ROM、SystemSerialNumber 和 SystemUUID。仓库只提供占位符。不要上传个人配置、原始引导日志或无线诊断包。
3. 将配套的 `EFI/BOOT` 和 `EFI/OC` 放在独立启动介质上，保留原 EFI 和双系统的 `EFI/Microsoft`。默认菜单等待手动选择。两个模板都保留内核地址随机化，AutoSlide 只调整日志。
4. 如遇黑屏或反复重启，先用原有介质启动，恢复配套的 BOOT 和 OC。不要只替换单个 OpenCore 文件。此机关闭了 SecureBootModel，`csr-active-config` 为 `03000000`，使用前请评估。

公开配置保留实机中已禁用的 `AppleALC-Tahoe.kext` 历史条目，未打包该文件。请保持禁用。Tahoe 音频使用 SimpleHDA。电池与触控服务的[源码补丁和核验说明](docs/Tahoe-25G429.md#zh)随本次更新提供。

<a id="recover-zh"></a>
### 旧版 HD620Kit 实验与恢复

只有安装过旧实验组件的机器需要处理这一节。KBLI915 1.0.3 和 KBLAccel 0.4 在测试中注册了加速设备，但 WindowServer 拒绝加载本地签名的 NVMTLDriver。登录进程随后多次崩溃。恢复 Apple 驱动后，WindowServer 和照片分析服务 `mediaanalysisd` 都连接到 IntelAccelerator，默认 Metal 设备完成了 4096 字节写入和读回。

1. 黑屏时从独立启动盘或 Windows 恢复**这台机器自己的**已知可用 EFI。保留 `EFI/Microsoft`。不要从旧的 `EFI/OC-HD620` 启动。旧实验的恢复脚本和备份只适用于当时的版本。
2. EFI 回退只改变引导。若安装过系统组件，按[历史恢复指南](docs/hd620-recovery.md#system)核对 `/Library/Extensions` 中的 KBLI915 和 KBLAccel，同时检查 `/Library/GPUBundles` 中的 NVMTLDriver 和 `nvmtl-allow.txt`。只处理本机实验安装的文件。不要卸载正在驱动屏幕的扩展或手工覆盖系统内核集合。
3. 进入 macOS 后用[只读命令](#check-gpu)检查实际的 Metal 插件和本次启动参数。预期看到 `AppleIntelKBLGraphicsMTLDriver`，没有 `nmx` 参数。磁盘上刚改过的 EFI 要到下次正常启动才会生效。

### 功能和限制

| 项目 | 实测情况和排查方法 |
| --- | --- |
| 双电池 | [QP114 双电池识别和回退](docs/Tahoe-25G429.md#zh)。接电时 BAT1、BAT2 均已识别，菜单栏合计、续航和离电切换待测。两块电池电压不同，不能直接相加 mAh。 |
| 显示与亮度 | 内屏 3200 × 1800，Metal 3 和亮度调节可用。移除 `niog=2` 后，稳定桌面两次共 725 个回调间隔没有时间倒退或达到 50 ms 的卡顿。登录高负载仍会超时。 |
| 音频 | Realtek ALC255 采用 [SimpleHDA 1.0.3](patches/SimpleHDA/README.md)、布局 71 和 `-shdavd`。26.6.2 已实测扬声器与麦克风。此前原生音频后端在 DspFuncLib 崩溃，排查时保留该参数。耳机切换及扩展坞音频仍待确认。 |
| 触控、睡眠与蓝牙 | 短时接电睡眠曾能唤醒，唤醒后枚举到两个多点触控设备，蓝牙恢复扫描。旧版曾连续出现 USB 后台唤醒，端口图更新后仍需验证长睡眠、离电、合盖和外设重连。 |
| 雷电和外屏 | Razer 雷电 4 扩展坞曾分别识别显示器和键鼠。原生分辨率、刷新率、热插拔及唤醒后同时可用仍待验证。 |
| 开机与关机 | 有两次交接后分别约 9、10 秒再次进入 OpenCore。日志没有对应的 panic 正文。成功和失败都出现过 `slide=2`，末行 `EXITBS:START` 不足以确定原因。关机曾停滞，HID 补丁仅针对 Darwin 25.6.0。 |
| 风扇和功耗 | 已启用原生 XCPM。窗口可见时约 10.5 W，静态遮挡时曾降至 2.83 W。熄屏期间也出现照片分析反复编译失败。无法读取风扇转速。保留睿频和 NVMe 保护。 |

### AirDrop、接力和通用剪贴板

- 主线配套使用 `AirportItlwm-AWDL1116.kext` 和 `BlueToolFixup-AWDL1116.kext`，保留 IntelBluetoothFirmware 2.5.0、`-btlfxboardid`。不要同时启用 itlwm。系统 Wi-Fi 菜单无需 HeliPort。
- 实机曾在加入 `-itlawdl` 后遇到启动异常，日用配置已移除此参数。此前也发生过自动重启，不能据此确定原因。原 [Fix31](https://github.com/Ersiter/Eric-AirportItlwm/blob/FIX31-20261109/README.md) 没有 AWDL 支持。
- 仅发现接口还不足以确认 AirDrop。需要与附近设备双向传输文件并核对内容。接力、通用剪贴板和即时热点也需要分别验证。无线异常时可恢复原有配套驱动和参数，或使用上方 itlwm 分支配合 HeliPort。

### 升级与自检

本机已启动 Tahoe 26.7.4（25G429），IOHIDFamily 的目标字节匹配，启动日志确认替换一次。更换系统版本前应重新核对。旧版记录见 [25G429](docs/Tahoe-25G429.md#zh) 和 [25G83](docs/Tahoe-25G83.md)。

**照片分析仍有 Metal 编译错误。** 恢复 Apple 加速后，一段约 9 分半的观察期内，`mediaanalysisd` 的 146 次编译请求都有对应失败记录。另一次系统 MPS 卷积测试中，24 次编译报错，73,728 个输出值仍全部符合预期。编译失败次数不能换算为受影响的照片数量。主线保留照片分析、睿频、显示效果和电源设置。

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

The reference Book One runs macOS Tahoe 26.7.4 (25G429) as MacBookPro16,2.
It has a Core i7-7500U, 16 GB of RAM, Intel HD 620, Wireless-AC 8260 and
a soldered Intel 600p with firmware PSF121C. This public EFI follows the
machine's regular OpenCore 1.0.7 DEBUG configuration. Personal identifiers,
boot logs and recovery files specific to the test machine are excluded.
The observations below cover several revisions. The complete public template
still needs a separate hardware boot test.

| Branch or snapshot | Wi-Fi | Use |
| --- | --- | --- |
| [main](https://github.com/widmonstertony/Porsche-Design-Book-One-OC/tree/main) | AirportItlwm 2.4.0, AWDL1116 | Tahoe 26.7.4 with Apple's Kaby Lake graphics driver and the system Wi-Fi menu |
| [Earlier Fix31 snapshot](https://github.com/widmonstertony/Porsche-Design-Book-One-OC/tree/e9aaddd6513e165b0ca68b88a93d60d588aa249c) | AirportItlwm Fix31 | Previous RELEASE build for comparison and wireless rollback |
| [tahoe-itlwm](https://github.com/widmonstertony/Porsche-Design-Book-One-OC/tree/tahoe-itlwm) | itlwm 2.3.0 + HeliPort | Earlier Tahoe recovery configuration |
| [ventura](https://github.com/widmonstertony/Porsche-Design-Book-One-OC/tree/ventura) | itlwm + HeliPort | Historical Ventura 13.0 snapshot |

**Intermittent restarts remain unresolved.** Two recent attempts returned
to OpenCore about 9 and 10 seconds after handoff without a matching panic
report. A final `EXITBS:START` line also appears on successful boots.
Keep independent boot media ready before trying another EFI.

### Book One picker artwork

The [preview](docs/BookOne.png) shows the background alone. The silver roofline sits above the boot volumes. This unofficial artwork changes only the OpenCanopy picker. The firmware splash, OS boot logo and volume icons stay intact.

The Book One boot log reports GoldenGate at 3200 × 1800 with UIScale 2. Existing GoldenGate users can copy just [Background.icns](EFI/OC/Resources/Image/Acidanthera/GoldenGate/Background.icns) into `EFI/OC/Resources/Image/Acidanthera/GoldenGate/` on the EFI partition. Keep any existing background for rollback. Remove the added file or restore the old one to revert. Other variants use their own folders. OpenCanopy centers the image and may crop it at lower resolutions.

Packed with OpenCore 1.0.7 `icnspack`. Run `python3 scripts/check_background.py` to validate the 1600 × 900 and 3200 × 1800 records, PNG checksums and preview. The artwork has passed offline checks. Its appearance at boot is still unconfirmed.

### Before booting

1. Run the [template checks](#checks) before personalization. Keep versioned bundle names and load order intact.
2. Set your own MLB, ROM, SystemSerialNumber and SystemUUID under `PlatformInfo → Generic` in a private copy. Keep your current working EFI offline.
3. Test the full `EFI/BOOT` and `EFI/OC` pair on independent boot media. Preserve `EFI/Microsoft` on dual-boot systems. The picker waits for manual selection.
4. If startup fails, boot from known working media and restore your complete personalized pair. Keep serials, boot logs and wireless diagnostics private.

<a id="recover-en"></a>
### Recovering from an older HD620Kit trial

This section applies only to machines that previously installed the trial.
The KBLI915 1.0.3 and KBLAccel 0.4 pair published an accelerator, but
WindowServer rejected the locally signed NVMTLDriver. Multiple login
processes crashed during the trial. Main omits HD620Lilu, both experimental
drivers, the companion plugin and all `nmx*` takeover arguments.

- If the screen stays black, restore a known working EFI for your own machine from Windows or an independent installer. Avoid the old `EFI/OC-HD620` entry. Recovery scripts and backups from prior trials match specific earlier revisions.
- Restoring the EFI leaves macOS components in place. Follow the [historical system recovery notes](docs/hd620-recovery.md#system) to identify KBLI915 and KBLAccel in `/Library/Extensions`. Also check `/Library/GPUBundles` for the trial's NVMTLDriver and `nvmtl-allow.txt`. Handle only confirmed trial files. Avoid unloading active graphics drivers or editing kernel collections manually.
- Verify the current graphics driver and boot arguments after boot. Expect `AppleIntelKBLGraphicsMTLDriver` and no takeover arguments. A changed EFI takes effect on the next normal boot.

<a id="check-gpu"></a>
#### 查看本次启动的显卡与接管参数 · Check the current graphics driver and takeover arguments

```sh
ioreg -r -c IntelAccelerator -l -d 1 | grep 'MetalPluginName'
sysctl -n kern.bootargs | tr ' ' '\n' | grep '^nmx'
```

第二条没有匹配项且系统命令执行成功，表示本次启动没有这类参数。

If sysctl succeeds, an empty second result means no trial arguments matched.

### Internal audio on Tahoe

The internal speakers and microphone were tested after a restart on 26.6.2.
Both were the default devices with two channels at 48 kHz. The Realtek ALC255
uses [SimpleHDA 1.0.3](https://github.com/laobamac/SimpleHDA/releases/tag/v1.0.3)
after Lilu 1.7.2, with `-shdavd` and `layout-id` 71 (data `47000000`) at
`PciRoot(0x0)/Pci(0x1F,0x3)`. SimpleHDA is limited to Darwin 25 and the
separate AppleALC entry ends at Darwin 24. No extra HAL package was used.
The disabled legacy entry for `AppleALC-Tahoe.kext` matches the machine's
configuration. That bundle is intentionally omitted. Leave the entry disabled.
See the [battery and touch service changes](docs/Tahoe-25G429.md#en) for
source patches and verification details.

- The [Book One audio patch](patches/SimpleHDA/README.md) limits polling
  of the Intel display codec when the external display paths are idle.
  Test HDMI audio after reconnecting a dock. The internal speaker and microphone
  were tested before the rebuild and survived two short wake cycles.
- Keep `-shdavd` to select the embedded generic backend. The native path
  previously panicked in DspFuncLib during AppleHDA input initialization.
- Layout 16 caused an input/output pin conflict on this machine. With layout
  71 the active speaker uses node 27 through DAC 2 and the microphone uses
  node 18 through ADC 8. The other output on node 20 has no independent DAC
  route. The headphone jack and external microphone still need testing.
- If audio blocks startup, disable SimpleHDA in a personalized offline copy
  of config.plist. Removing only `-shdavd` would select the native path again.

### Graphics and reliability

The 3200 × 1800 internal panel has working brightness controls and Metal 3.
After returning to the Apple driver, WindowServer and `mediaanalysisd`
both held queues on IntelAccelerator. A command on the default Metal device
wrote and read back 4096 bytes correctly. This configuration uses
WhateverGreen 1.7.1, `disable-telemetry-load` and a framebuffer 0 limit for
`force-online`. It omits `rps-control`.

**Photos shader failures persist.** In a separate observation lasting about
9½ minutes, all 146 shader requests from `mediaanalysisd` had matching
build failures. A synthetic system MPS convolution test recorded 24 failures
and still produced 73,728 correct output values. Compiler events cannot
be converted into a count of failed photos.

The panel reported 260–261 ms for power-on after setting
`framebuffer-camellia` to zero. The short VBlank warning may recur.
Connector 0 flags `98010000` retain display audio power. A separate
`niog=2` test eliminated the warning but introduced repeated CoreVideo
timestamp reversals, so both templates omit it.

### Battery, input and wake

- VirtualSMC, SMCProcessor and SMCBatteryManager are based on 1.3.8.
  The QP114 battery plugin polls both packs. If the firmware supplies no
  current, it estimates the rate per pack over the measured time interval.
  The first sample after wake or a change in power direction may show zero.
  [Both slots appeared on AC](docs/Tahoe-25G429.md#en). Combined menu-bar
  reporting, battery health, runtime and unplugging still need verification.
  The pack voltages differ, so adding their mAh readings gives a misleading total.
- `USBPorts-QP114.kext` marks the built-in hub at SS01 as internal (255).
  All 15 mapped ports and USB wake remain enabled. `VoodooI2CServices-QP114.kext`
  checks for a missing parent during device removal. Enable only one port map
  and one copy of the I²C service. Leave the original nested service disabled.
- Short manual sleep on AC worked with an earlier configuration. After wake,
  both multi-touch devices appeared and Bluetooth scanning resumed. Repeated
  USB wakeups occurred before the changes. Long sleep, lid closure and wake
  on battery still need testing.
- The Razer Thunderbolt 4 dock has driven a display and USB input devices
  in earlier tests. Confirm display resolution, refresh rate, hot-plug and
  simultaneous operation after wake.

### Wi-Fi, Bluetooth and AirDrop

Main uses the [November 16 Tahoe test package](https://github.com/Ersiter/Eric-AirportItlwm/releases/tag/test-20261116)
for the AC 8260. The upstream archive SHA-256 is
`4b6bfec5dfbdf8afa854a18b48b8b2dd912284fbea35874da00cc13bffbd881a`.

- Pair `AirportItlwm-AWDL1116.kext` (2.4.0) with `BlueToolFixup-AWDL1116.kext`
  (2.7.3). Keep Lilu first. AirportItlwm is limited to Darwin 25. Use the
  system Wi-Fi menu. Leave itlwm disabled and keep the system IO80211 and
  Skywalk components intact.
- The test machine had startup trouble with `-itlawdl`, so the daily EFI omits
  that argument. Earlier restarts predate it. AirDrop remains unverified.
  The previous [Fix31 release](https://github.com/Ersiter/Eric-AirportItlwm/blob/FIX31-20261109/README.md)
  lacks AWDL support.
- Run `python3 scripts/continuity.py` for local interface and driver status.
  Verify AirDrop with a file transfer in both directions and compare the
  contents. Test Handoff, Universal Clipboard and Instant Hotspot separately.
- If Wi-Fi fails, restore a known working pair of wireless drivers and the
  matching boot arguments, or use the itlwm branch with HeliPort at login.
  Keep a personalized backup on separate boot media.

### Update planning

Tahoe 26.7.4 reached the desktop. The 25G429 kernel collection matched
the IOHIDFamily patch and OpenCore reported one replacement. Check the
new kernel collection before updating. Earlier [25G429](docs/Tahoe-25G429.md#en)
and [25G83](docs/Tahoe-25G83.md) records describe the builds tested at the time.

### Boot and power

- Both templates let OpenCore choose an available slide. The default keeps
  verbose boot and file logging. `RequestBootVarRouting` is enabled.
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
- XHC wake is scoped to the QP114 DSDT. Shutdown stalls have occurred.
  The IOHID termination workaround targets Darwin 25.6.0 only.
  Review both before changing firmware or OS.
- The AC 8260 uses IntelBluetoothFirmware 2.5.0 and BlueToolFixup 2.7.3.
  `-btlfxboardid` is enabled. IntelBTPatcher stays disabled after an earlier panic.
- The 600p retains NVMeFix and zero `ps-max-latency-us`. NoTouchID and
  CtlnaAHCIPort remain disabled. No SATA AHCI controller was detected.
  The experimental shutdown SSDT, paired `_PTS` rename and FadtEnableReset stay off.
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
  Use the timestamps to correlate failures with separate panic reports.
- For fan noise, compare the same workload with and without active rendering.
  The desktop measured about 10.5 W with the app visible. A static cover
  previously measured 2.83 W. The display-off interval also included repeated
  Metal compilation errors from Photos analysis. No fan RPM sensor was available.


## Software license

Original configuration, scripts and documentation by widmonstertony may be used, modified and distributed commercially under the [MIT License](LICENSE). Keep the copyright and permission notice in all copies or substantial portions of the software.

Third-party material, including bootloaders, kexts, firmware, drivers, binaries, patches and artwork, remains under its own terms. Keep all upstream notices.
