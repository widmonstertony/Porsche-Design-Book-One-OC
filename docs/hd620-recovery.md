# HD 620 黑屏恢复 · HD 620 black screen recovery

[中文](#zh) · [English](#en) · [Windows](#windows) · [U 盘 / USB](#usb) · [README](../README.md)

<a id="zh"></a>
## 中文

**黑屏、卡在苹果标志或自动重启时，先回到原引导。通常不用删文件。**

1. 如果已经回到固件菜单，直接选择原有启动项。如果仍能操作，请正常关机。完全无响应时才长按电源关机，未保存的工作可能丢失。
2. 断开实验启动介质，保持接电，重新开机。默认引导顺序未改时，让机器照常启动。如果需要手动选择，从固件的一次性启动菜单选原有引导项。具体按键和按文件启动功能尚未在这台 Book One 上确认。
3. 如果固件允许按文件启动，确认选中内置盘的 EFI 分区，选择下表中的任一原引导文件。到达原 OpenCore 菜单后选 macOS。**不要在原 OpenCore 或从它打开的 OpenShell 中再启动另一份 OpenCore。**
4. 进入桌面后按[恢复检查](#check)核对。若固件持续选中实验目录，可以从 [Windows](#windows) 或[另一份可独立启动的 U 盘](#usb)将它改名。原配置无需替换。

| 内置 EFI 分区上的路径 | 用途 |
| --- | --- |
| `\EFI\OC\OpenCore.efi` | 原 OpenCore，配套的 `EFI/OC/config.plist` 保持原样 |
| `\EFI\BOOT\BOOTx64.efi` | 原引导入口，加载原 OpenCore |
| `\EFI\OC-HD620\OpenCore.efi` | 实验入口，恢复时跳过 |
| `\EFI\Microsoft\` | Windows 启动目录，保留 |

[OpenCore 1.0.7 支持从其他目录直接启动](https://github.com/acidanthera/OpenCorePkg/blob/1.0.7/Docs/Configuration.tex#L524-L532)，[发现已运行的实例时会退出](https://github.com/acidanthera/OpenCorePkg/blob/1.0.7/Application/OpenCore/OpenCore.c#L279-L292)。若要进行一次实验，只在固件支持直接选择文件、原引导和备用入口都可用时，选择实验目录中的 `OpenCore.efi`。不要将它设成永久默认项。启动菜单里选同一个 macOS 卷不会切换引导配置。

**如何分辨两套引导**　本机原引导使用 Porsche 图形菜单。实验目录使用 OpenCore 内置文本菜单，两者都等你选系统。菜单外观只作提示，进系统后请按下方命令核实。若没有按文件启动选项，请保留默认路径。不要把实验文件覆盖到原目录。关于进入设置界面的按键，有[同型号用户记录](https://www.amon.de/2018/09/24/wie-man-ins-porsche-design-book-one-bios-kommt/)提及开机时按 F2 或 Delete，具体选项随固件变化。

### 适用范围

- 适用于单独部署的 `EFI/OC-HD620`。仓库提供恢复说明。公开配置含占位符，请保留自己电脑原来的 MLB、ROM、序列号和 UUID。请勿将私人配置或原始日志提交到仓库。
- 只读规则插件 `HD620Lilu` 可以留在原配置里。接管实验使用 `KBLI915`（NMXGPU）与 `KBLAccel`（NMXAccel）。机器只有一块 HD 620，接管失败时内外屏都可能黑屏。此候选的外屏功能仅支持镜像，独立接管、系统级 Metal、照片分析、睡眠唤醒和黑屏后自动回退均未完成实机验证。
- 配套的 `/Library/GPUBundles/NVMTLDriver.bundle` 和 `/Library/GPUBundles/nvmtl-allow.txt` 位于 macOS 卷。本机部署前没有同名项目。切回原 Apple 显卡配置后，原配置不会通过实验加速器加载该插件。改名 EFI 目录不会卸载这两个文件，恢复启动也无需删除它们。
- 之前已发生过约 10 秒后返回 OpenCore 的故障。仅凭这一现象无法归因到新驱动。如果原引导也无法启动，先使用已验证的独立 EFI 保存故障日志。检查原来的 `EFI/BOOT` 和 `EFI/OC` 是否完整。若它们损坏，再从本机的配套备份恢复这两个目录。不要抹盘、格式化 EFI、清空 NVRAM、盲删 kext 或覆盖 Windows 目录。

<a id="en"></a>
## English

**For a black screen, a stalled Apple logo or an unexpected restart, return to the original loader first. Normally no files need to change.**

1. If you already see firmware options, select the original entry. If the computer responds, shut down normally. Hold the power button only if it is completely unresponsive. Unsaved work may be lost.
2. Disconnect any experimental boot media, stay on AC power and turn the machine on. Let the usual loader start if the boot order is unchanged. Otherwise use the firmware’s one-time boot menu. The key combination and file picker availability remain unconfirmed on this Book One.
3. If firmware supports selecting a file, identify the internal EFI partition and choose either original path below. Select macOS in the original OpenCore picker. **Do not launch another copy of OpenCore from the current picker or its OpenShell.**
4. [Verify the restored session](#check). If firmware keeps selecting the experimental directory, rename it from [Windows](#windows) or [a separate bootable USB](#usb). Keep the original configuration intact.

| Path on the internal EFI partition | Purpose |
| --- | --- |
| `\EFI\OC\OpenCore.efi` | Original OpenCore with its original `EFI/OC/config.plist` |
| `\EFI\BOOT\BOOTx64.efi` | Original bootstrap loader for OpenCore |
| `\EFI\OC-HD620\OpenCore.efi` | Experimental entry. Skip it during recovery. |
| `\EFI\Microsoft\` | Windows boot files. Preserve them. |

[OpenCore 1.0.7 supports direct startup from another directory](https://github.com/acidanthera/OpenCorePkg/blob/1.0.7/Docs/Configuration.tex#L524-L532) and [exits if it detects an existing instance](https://github.com/acidanthera/OpenCorePkg/blob/1.0.7/Application/OpenCore/OpenCore.c#L279-L292). For a one-time experiment, select the experimental `OpenCore.efi` from firmware only when direct file boot, the original loader and a recovery loader are available. Leave the default boot order unchanged. Selecting the same macOS volume in a running picker will not switch configurations.

**Telling the two loaders apart**  The normal loader on this machine has a graphical Porsche picker. The trial uses OpenCore’s built-in text picker. Both wait for a selection. Verify the running session below, as a text menu alone does not prove which loader started. If firmware cannot select a file, leave the default loader intact. Do not copy trial files over it. [A Book One owner](https://www.amon.de/2018/09/24/wie-man-ins-porsche-design-book-one-bios-kommt/) reports F2 or Delete at power-on for setup. Firmware options may vary.

### Scope and limits

- This guide covers a separately deployed `EFI/OC-HD620` directory. The public configuration uses placeholders. Keep this machine’s existing MLB, ROM, serial number and UUID. Keep personal configurations and raw logs private.
- The original configuration may retain the read-only `HD620Lilu` rules plugin. The takeover pair consists of `KBLI915` (NMXGPU) and `KBLAccel` (NMXAccel). The Book One has one HD 620. Both displays may go dark if takeover fails. This candidate supports external mirroring only. Hardware ownership, system-wide Metal, Photos analysis, sleep and wake, and automatic recovery from a black screen remain unverified on the machine.
- The companion files `/Library/GPUBundles/NVMTLDriver.bundle` and `/Library/GPUBundles/nvmtl-allow.txt` reside on the macOS volume. Neither path existed on the test machine before this deployment. The original Apple graphics configuration does not load the plugin through the experimental accelerator. Renaming the EFI directory leaves these files in place. Boot recovery does not require deleting them.
- Returns to OpenCore after roughly ten seconds predate this test. That symptom alone cannot identify the cause. If the original loader also fails, use a known working independent EFI and save available logs. Check the original `EFI/BOOT` and `EFI/OC`. If damaged, restore the matched pair from this machine’s backup. Preserve Windows, the EFI partition, NVRAM and the original kexts.

<a id="windows"></a>
## Windows · 可选停用实验入口 / Optional deactivation

从固件直接进入 Windows Boot Manager，在已安装的 Windows 里以管理员身份打开 PowerShell。示例使用空闲盘符 `S:`。[mountvol /S](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/mountvol) 挂载 Windows 使用的 EFI 系统分区。它可能与 OpenCore 所在的分区不同。核对硬盘型号、分区和两个目录。挂载失败、目录不符或不确定时停止。

Start Windows Boot Manager directly from firmware. Open PowerShell as administrator in the installed Windows system. Use a free letter such as `S:`. [mountvol /S](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/mountvol) mounts the Windows EFI system partition. OpenCore may be on a different partition. Check the disk model, partition and both directories. Stop if mounting fails, the paths differ or you are uncertain.

```powershell
mountvol S: /S
Get-Partition -DriveLetter S | Format-List DiskNumber, PartitionNumber, Type, Size
Get-Partition -DriveLetter S | Get-Disk | Format-Table Number, FriendlyName, Size
Get-ChildItem -Force S:\EFI
Get-Item S:\EFI\OC\OpenCore.efi, S:\EFI\OC-HD620\OpenCore.efi
```

仅在确认分区和两个目录后，按需运行下段。它只改实验目录名，遇到同名目录会停止。

After confirming the correct partition and both directories, optionally run the following block. It renames only the experimental directory and stops if the destination exists.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $base = 'S:\EFI'
    $target = Join-Path $base 'OC-HD620.disabled'
    foreach ($file in 'BOOT\BOOTx64.efi', 'OC\OpenCore.efi', 'OC\config.plist',
                       'OC-HD620\OpenCore.efi', 'OC-HD620\config.plist') {
        if (-not (Test-Path -LiteralPath (Join-Path $base $file) -PathType Leaf)) {
            throw "Missing $file. Check the partition."
        }
    }
    if (Test-Path -LiteralPath $target) { throw 'Destination already exists' }
    [System.IO.Directory]::Move((Join-Path $base 'OC-HD620'), $target)
    Get-Item -LiteralPath "$base\OC\OpenCore.efi", "$target\OpenCore.efi"
}
```

结束后只移除本次创建的挂载点。Only remove the mount point you created in this session.

```powershell
mountvol S: /D
```

<a id="usb"></a>
## U 盘 · macOS Recovery from USB

从固件菜单选用另一份能独立启动的 U 盘。进入 macOS 恢复或安装器的「实用工具 → 终端」，无需安装系统。运行 `diskutil list`，找到内置物理盘上存放 OpenCore 的 EFI 分区。将下例中的 `diskXsY` 替换成它的实际标识符。不要照搬旧编号，不要选择 U 盘或 APFS 卷。

Choose a separate working USB in firmware. Open **Utilities → Terminal** in macOS Recovery or the installer. No installation is needed. Run `diskutil list` first. Replace `diskXsY` below with the actual EFI partition on the internal physical disk holding OpenCore. Disk numbers may change. Exclude the USB and APFS volumes.

```sh
ESP=diskXsY
diskutil info "$ESP"
```

核对后挂载。如果挂载失败、挂载点不符或目录不完整，停止操作。Confirm the partition, then mount it. Stop if mounting fails, the mount point differs or any directory is missing.

```sh
MOUNT=$(mktemp -d /tmp/BookOneEFI.XXXXXX)
diskutil mount -mountPoint "$MOUNT" "$ESP"
diskutil info "$ESP"
BASE="$MOUNT/EFI"
ls -l "$BASE" "$BASE/OC/OpenCore.efi" "$BASE/OC-HD620/OpenCore.efi"
```

确认无误后，按需将实验目录改名。确认两个文件都列出，看到 `Verified` 后卸载。After checking the paths, optionally rename the experimental directory. Confirm both files are listed and look for `Verified` before unmounting.

```sh
(
    set -e
    test -n "$MOUNT"
    test "$BASE" = "$MOUNT/EFI"
    test -f "$BASE/BOOT/BOOTx64.efi"
    test -f "$BASE/OC/OpenCore.efi"
    test -f "$BASE/OC/config.plist"
    test -f "$BASE/OC-HD620/OpenCore.efi"
    test -f "$BASE/OC-HD620/config.plist"
    test ! -e "$BASE/OC-HD620.disabled"
    mv "$BASE/OC-HD620" "$BASE/OC-HD620.disabled"
    ls -l "$BASE/OC/OpenCore.efi" "$BASE/OC-HD620.disabled/OpenCore.efi"
    sync
    echo Verified
)
```

```sh
diskutil unmount "$ESP"
```

<a id="check"></a>
## 恢复检查 · Verify recovery

选择原引导，进入 macOS 后在终端执行以下只读检查。Select the original loader, boot macOS and run these read-only checks in Terminal.

```sh
sysctl -n kern.bootargs
ioreg -r -c IntelAccelerator -d 1 | grep 'MetalPluginName'
```

原 Apple 路径应显示 `AppleIntelKBLGraphicsMTLDriver`，启动参数中不应再有 `nmxintel=1` 或 `nmxaccel=1`。若仍有实验参数或命令没有结果，先核对实际启动的 EFI。不要继续改其他分区。要恢复已改名的实验入口，只在原实验目录名空闲时，将 `OC-HD620.disabled` 改回 `OC-HD620`。

The original Apple path should show `AppleIntelKBLGraphicsMTLDriver` with neither `nmxintel=1` nor `nmxaccel=1` in the boot arguments. If either remains or the command returns no result, check which EFI actually booted before changing anything else. To restore a renamed test entry, rename `OC-HD620.disabled` back to `OC-HD620` only if that original name is free.

### 实验启动后 · After a trial boot

实验配置只在 Darwin 25.6.0 下启用两项新增的 Kernel/Add，保留原有的显卡、存储和无线组件。下面的检查仅查看设备发布状态。若桌面都没出现，请直接按上面的路径恢复，别反复尝试。

The two additional Kernel/Add entries target Darwin 25.6.0. The existing graphics, storage and wireless components remain present. These checks only inspect device publication. If the desktop never appears, use the recovery path above instead of repeating the test.

```sh
sysctl -n kern.bootargs
ioreg -r -c NMXGPU -d 1 | grep -E 'NMXGPU|KBLAttach|KBLPair'
ioreg -r -c NMXAccel -d 1 | grep -E 'NMXAccel|KBLAccelPublished|KBLPairAck|MetalPluginName'
ls -l /dev/dri
```

实验参数和文件存在仅表明已经请求加载。核对 `KBLPairAck` 为 0、`KBLAccelPublished` 为真，以及真实的 `renderD*` 字符设备。即使以上都符合，也需要另外验证 WindowServer 和照片分析。不要手动创建节点、强制切换显示服务，或关闭系统安全保护。

Boot flags and files alone only indicate a request to load. Look for a zero `KBLPairAck`, a true `KBLAccelPublished` and a real `renderD*` character device. WindowServer and Photos still need independent verification. Do not create placeholder nodes, force a display switch or disable system security protections.
