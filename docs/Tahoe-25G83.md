# Book One testing on Tahoe 26.6.2 (25G83)

## Startup

The latest restart completed userspace teardown in 7.155 seconds. The first
OpenCore log began about seven seconds later. Both captured attempts reached
`EXITBS:START` with 21 successful injections. The previous configuration
injected 23. Both profiles now disable NoTouchID and CtlnaAHCIPort. Neither
change eliminated early resets. The firmware reported MAT 0 and usable
slides 0–15.

| Configuration | Slide | Next evidence |
| --- | --- | --- |
| Previous | 9 | New OpenCore log 9 seconds after handoff began |
| Previous | 7 | New OpenCore log 10 seconds after handoff began |
| Previous | 2 | Kernel log about 4 seconds later, then desktop |
| Current | 2 | New OpenCore log 9 seconds after handoff began |
| Current | 10 | Kernel log about 3 seconds later, then desktop |

Of 54 distinct logs, 49 recorded both handoff and slide. Sixteen showed a
9–11 second interval to the next start across several configurations.
This is a proxy for retries. The gap
includes firmware POST and cannot distinguish manual from automatic resets.
Slides 2 and 3 appear in both successful and interrupted attempts. Earlier
fixed slide 5 also had short retries. Keep address randomization enabled.

The interrupted attempts left no usable panic or kernel trace. On the earlier successful
attempt, NVMe initialization completed after two assertions. The first observed
SimpleHDA and KBL framebuffer probes occurred about 24 seconds after handoff.
The earlier resets predate those stages on the successful timeline. Logs from a
successful run cannot identify the driver that failed on a different run.

The [OpenCore retry option](https://github.com/acidanthera/OpenCorePkg/blob/1.0.7/Docs/Configuration.tex#L1560-L1571)
handles a returned ExitBootServices error. It cannot handle an immediate reset.
The [firmware memory settings](https://dortania.github.io/OpenCore-Install-Guide/troubleshooting/extended/kernel-issues.html)
are specific to this machine. Keep slide selection automatic. Do not infer
an EFI memory error solely from the last printed handoff line.

To compare logs already collected without rebooting, run
`python3 scripts/boot_history.py /path/to/saved/logs`. This prints firmware
times, gap lengths, slide values, retry settings and successful injection
counts. Files share one row per filename timestamp. Missing events yield empty
fields. The short-gap threshold is 15 seconds. A RELEASE log can omit debug
details. Keep raw logs, private EFI files and panic reports off public Git.

## Sleep and audio

| Check | Earlier configuration | Panel and Bluetooth changes | Additional niog=2 trial |
| --- | --- | --- | --- |
| Short AC sleep | 236 s | 82 s | 177 s |
| Panel power | Timed out, status after 2123 ms | 260 ms | 261 ms |
| System wake transition | 2.49 s | 0.64 s | 1.28 s |
| VBlank timer | 51 ms | 51 ms | No timeout observed |
| Bluetooth | H4BC, 1201, service restart | USB, 1205 and 408, scan recovered | Same service, USB re-enumerated, scan recovered |

The public configuration follows the middle column for panel and Bluetooth
settings. Sleep has yet to be retested after disabling the two kexts.
A 408 version query warning also appeared during the earlier boot, followed by stack initialization
25 ms later. Neither 408 nor 1205 recurred during the last wake. The USB device
still re-enumerated. Peripheral reconnection, battery sleep, long sleep,
lid wake and a dock connected throughout sleep remain unverified.

- The XHC patch matches the SKL-ULT DSDT with length 163131. It restores the
  original XPRW call only for XHC, GPE 0x6D. Never broaden it to every device.
- The IOHID patch follows [Dortania b7a0e07](https://github.com/dortania/OpenCore-Legacy-Patcher/commit/b7a0e07b6eaac29a440c9cf234f3bca3907480c8).
  It targets one didTerminate sequence in Darwin 25.6.0. The original shutdown
  panic signature has not recurred in the latest checks. A separate older
  memory corruption report remains unexplained.
- Two multitouch devices, two pointing devices, speaker and mic endpoints
  were present before and after wake. Enumeration alone cannot confirm sound
  quality, recording or gestures.
- The [audio change](../patches/SimpleHDA/README.md) and display power setting
  were tested together. No CAD timeouts were observed on the last wake.

## Power and display timing

During a 20-second AC sample under the niog trial the CPU frequency varied
from 1.34 to 2.61 GHz. The CPU die was 71–80 °C and estimated package power
averaged 10.2 W including graphics. Thermal pressure was nominal. Package
idle residency reported zero. These are workload samples, not idle benchmarks.
WindowServer accounted for 75–90% of tracked GPU time in three later samples.
The monitoring app was open. Fan RPM was unavailable. No fan or performance
policy was changed. The existing [render standby workaround](https://dortania.github.io/OpenCore-Post-Install/universal/sleep.html)
can affect power use. This machine previously had NVMe link-loss panics.

The niog trial produced 186 backwards CoreVideo output timestamps in 364
intervals after wake. Actual callbacks had a 16.68 ms median. Core Animation
showed no backwards timestamps. The next boot confirmed that `niog=2` was
absent. Login still recorded a 51 ms VBlank timeout. Under load, 175 of
316 callback intervals lasted at least 50 ms even though timestamps stayed
monotonic. Two later desktop runs covered 725 intervals with no reversals
or intervals of 50 ms or more. Median callbacks were 16.66 and 16.67 ms.

| Estimated package power on AC | Previous | Current |
| --- | ---: | ---: |
| Static view covering the desktop | 3.52 W | 2.83 W |
| App window visible | 10.70 W | 10.64 W |

These short medians exclude the first three readings. Workloads varied.
The visible desktop still drew about 10 W. A separate CPU report attributed
90 CPU seconds over 138 seconds to a Metal compiler working for
`mediaanalysisd`. Compilation failures recurred while three standalone
Metal compute tests passed. Photos analysis remains enabled. The cause of
the failures and their effect on fan speed remain open.

The installer also repeatedly scanned 13 stale directories after login.
Local cleanup is separate from the EFI. The next login will show whether
the repeated scan stops. This cannot explain a reset before login.

## Recovery

Use a separate bootable recovery EFI with your own platform identifiers.
Restore the complete previously working EFI/OC and matching EFI/BOOT as a pair
if the new combination fails. Preserve Microsoft boot files. The previous
[main snapshot](https://github.com/widmonstertony/Porsche-Design-Book-One-OC/tree/9f1f83fe65c6ce42b1a4eb378e1892c8d7b53823)
keeps NoTouchID and CtlnaAHCIPort enabled. See the [branch table](../README.md)
for different Wi-Fi and OS profiles.

## 中文实测记录

主线维护 Tahoe 26.6.2。两份配置均停用 NoTouchID 和 CtlnaAHCIPort，保留文件以便回退。
本轮采集到两次引导，各注入 21 项。第一次交接后 9 秒又回到 OpenCore，第二次进入桌面。
失败时没有留下可用的内核调用栈。slide=2 既有成功也有失败记录，继续保留地址随机化。

接电手动短睡已成功唤醒，内屏上电约 260 毫秒。最后一次唤醒未见蓝牙 1205、408，
但开机仍出现过 408。触控和内置音频端点仍在，长睡眠、电池、合盖、扩展坞和外设重连待验证。
本次确认 niog=2 已移除。稳定桌面的 725 个间隔没有时间倒退或超过 50 毫秒的停顿。
登录时仍有同步超时，高负载时仍会卡顿。本轮尚未复测睡眠唤醒。
静态遮挡时封装功耗约 2.83 W，窗口可见时约 10.64 W，风扇转速无法读取。
照片分析期间有反复的 Metal 编译失败，未关闭照片分析或限制性能。安装残留清理仅在本机进行。
公开版保留 OpenCore RELEASE，音频驱动为同源码重新编译，尚未对这套公开文件做整机启动测试。
使用前替换四项机器标识并保留可启动的恢复介质。不要覆盖 Windows 启动目录。

### 补充复测 / Follow-up checks

本轮 16 份 DEBUG 日志中有 4 份出现短间隔重试。最后一对日志在低 4 GB
的可用页数、可用 slide 范围、驱动注入数和 HID 替换次数上相同。两次均没有留下
能解释快速复位的内核调用栈。保留地址随机化，不改内存映射策略。

屏幕关闭约 31 分钟期间，照片分析产生 40,516 条 Metal 编译失败记录。让系统重新生成
该服务的两组缓存后仍有失败。保留照片分析功能，本仓库不安装任何缓存清理脚本。

Four of 16 DEBUG records preceded short retries. The latest pair had
identical free-page counts below 4 GB, available slides, injection counts
and IOHID replacement counts. No panic trace explained the reset.
Automatic slide selection and memory mapping settings remain unchanged.

During roughly 31 minutes with the screen off, the log recorded 40,516
Metal compilation failures for mediaanalysisd. The errors recurred after
the service regenerated its two active Metal caches. With a visible app,
short samples showed median CPU core power of 2.63 W while analysis and
compilation were quiet and 5.38 W while busy. These samples cannot establish
a fan speed or a causal effect of the cache change.
