# Tahoe 26.7.4 · 25G429 · Book One QP114

[中文](#zh) · [English](#en) · [26.6.2](Tahoe-25G83.md)

<a id="zh"></a>
## 双电池与启动

测试机在接电且底座连接时，原来只枚举 BAT1。应用本次改动后，系统同时枚举 BAT1 和 BAT2。一次启动后的三轮采样和稍后的手动读取均显示 B0、B1 在位，有独立的电压与容量读数。已核对实机加载的 SSDT 与仓库 AML 完全相同，DSDT 中 X2ST 出现一次，运行中的插件 UUID 也符合预期。

- 在固件提供的 BAT2 方法返回零时，macOS 仍能枚举空槽，电池在位位留给固件判断。补丁只匹配这份 DSDT 的 46 字节方法体，限制表长 163131 和 OEM 表 ID。不要在其他固件上单独加载 SSDT。
- [电池插件补丁](../patches/SMCBatteryManager/refresh.patch)让第一块电池未充满时，第二块仍得到轮询。电源菜单仍可能显示单块电池。没有验证离电续航、低电量切换、拆卸底座或容量准确度。两块电压不同，不能直接相加 mAh。读数异常时保持接电。
- 两条原有 HPET 和 GPRW 替换限定在 DSDT。此轮成功进入桌面，在保留的最近 15 分钟引导记录中只见一次交接。IOHIDFamily 目标字节匹配，OpenCore 实际替换一次。偶发自动重启、关机停顿和长睡眠仍待验证。
- 当前主线已同步 OpenCore 1.0.7 DEBUG、AWDL1116 和内置集线器端口图，保留 Apple 的 Kaby Lake 显卡驱动，未启用 `-itlawdl`。[旧版 RELEASE 和 Fix31](https://github.com/widmonstertony/Porsche-Design-Book-One-OC/tree/e9aaddd6513e165b0ca68b88a93d60d588aa249c) 仍可回查。先在独立启动介质上写入自己的身份信息。
- [电流估算修正](../patches/SMCBatteryManager/qp114.patch)在固件未提供电流时按每块电池实际经过的时间计算。切换供电或唤醒后重新取样。该补丁接在双槽轮询修正之后。读数仅供参考，无法改变电池健康状态。
- [VoodooI2CServices 修正](../patches/VoodooI2CServices/detach.patch)在设备移除时检查并持有父节点。只启用独立 QP114 服务，保留 VoodooI2C 内原有的服务副本供回退。未关闭 USB 唤醒，长睡眠仍待验证。

### 如何复核和回退

下方命令只读 SMC。B1 的 `no key` 表示没有可读接口，`not present` 表示接口存在且报告未在位。若要回退，在离线 EFI 中同时禁用 SSDT-B2ST 和 BAT2 重命名，将 QP114 插件路径改回 SMCBatteryManager-1.3.8.kext。保持仅一个电池插件启用。也可恢复此前可启动的完整 EFI。

### Metal 和风扇

相邻两次短采样的封装功耗和温度中位数分别为 2.41 W、53°C 和 13.82 W、95.5°C。后者同时出现 MTLCompilerService 高 CPU 使用率和照片服务编译失败。窗口绘制也会增加功耗。没有读取到可靠的风扇转速。仓库不调整温控、睿频、照片分析或系统显卡文件。独立测试中替换四处类型转换可以消除该测试的编译错误，系统仍受影响。

<a id="en"></a>
## Battery and boot verification

With the base attached on AC, the diagnostic unit went from BAT1 alone to BAT1 and BAT2.
Three checks after boot and a later manual reading showed independent B0 and B1 presence,
voltage and capacity. The live SSDT matched the published AML byte for byte. The DSDT
contained one X2ST and the patched plugin UUID was present. The battery menu can still
show one pack. Runtime, capacity accuracy, unplugging and detaching remain unverified.
Do not add mAh across packs at different voltages. Stay on AC if readings are erratic.

The targeted rename requires a 163131-byte SKL-ULT DSDT and one exact 46-byte match.
On Darwin the wrapper keeps the slot visible when firmware returns zero, leaving the
battery presence bit clear. Check the firmware before using this pair. The plugin polls
every present battery even when the first pack is below full charge. HPET and GPRW
renames are now limited to the DSDT.

One handoff appeared in the 15-minute boot window for this successful login.
The IOHIDFamily input matched and OpenCore applied one replacement. Early restarts,
shutdown hangs and long sleep remain open. The public templates now match
OpenCore 1.0.7 DEBUG and AWDL1116 without the AWDL argument. Apple Kaby Lake
graphics remains active. The [previous RELEASE and Fix31 snapshot](https://github.com/widmonstertony/Porsche-Design-Book-One-OC/tree/e9aaddd6513e165b0ca68b88a93d60d588aa249c)
is available for rollback. Personalize and test on separate boot media first.

### Read the two slots from the repository root

```sh
build_dir="$(mktemp -d)"
clang -fobjc-arc -framework AppKit -framework IOKit scripts/battery_slots.m -o "$build_dir/slots" && "$build_dir/slots"
```

A missing key and an empty slot are different outcomes. For rollback, disable both
SSDT-B2ST and the BAT2 rename in an offline EFI. Restore the bundle path to
`SMCBatteryManager-1.3.8.kext` and keep only one battery plugin enabled.
Alternatively restore your previous bootable EFI.

### Source and validation

Use [VirtualSMC 1.3.8](https://github.com/acidanthera/VirtualSMC/tree/1.3.8)
with its Lilu headers and MacKernelSDK dependencies. Apply
[refresh.patch](../patches/SMCBatteryManager/refresh.patch) followed by
[qp114.patch](../patches/SMCBatteryManager/qp114.patch) at the source root
with `git apply`. The second patch uses elapsed time per pack to estimate missing
current readings and starts fresh after wake or power transitions. It cannot
repair a failing cell. Build the SMCBatteryManager Release target for x86_64.
The public copy has debug symbols stripped with `strip -S`. All eight file-backed sections,
the imported symbols and the UUID match the tested copy. See the
[license](../Licenses/VirtualSMC/LICENSE.txt). Compile the
[ACPI source](../patches/SMCBatteryManager/SSDT-B2ST.dsl) with iASL 20250404.
Use the repository checks before personalization. The combined public EFI has only
been checked offline.

For the touch service, apply [detach.patch](../patches/VoodooI2CServices/detach.patch)
inside the [VoodooI2CServices source directory](https://github.com/VoodooI2C/VoodooI2C/tree/v2.9.1/Dependencies/VoodooI2CServices)
from VoodooI2C 2.9.1. The service checks and retains its parent during removal.
Only the standalone QP114 service is selected. The original nested plugin stays
available for rollback. USB wake remains enabled.

### Metal and fan noise

Short sampling windows produced package medians of 2.41 W at 53°C and 13.82 W at
95.5°C. The latter coincided with high compiler CPU use and repeated Photos analysis
build errors. Desktop compositing is a separate contributor. No reliable fan RPM
was available. A local synthetic test avoided compiler errors with four vector
conversions. The system service still fails. Neither template changes thermal controls,
Turbo Boost, photo analysis or the system graphics driver.
