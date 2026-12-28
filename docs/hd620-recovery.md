# HD 620 启动与恢复 · HD 620 startup and recovery

> **历史资料**　当前主线采用 Apple 原生加速，不需要安装实验驱动。本页的自动还原示例只适用于旧版参数和文件齐全的机器。1.0.3 / 0.4 试验使用 `nmxintel=103` 和 `nmxaccel=4`。旧备份可能还引用 `HD620Lilu.kext`，若已移除该插件，请使用自己完整且不含实验项的 EFI。不要套用旧版命令或跳过版本检查。
>
> **Historical guide**　Main uses Apple graphics. The recovery examples below require the original files and matching trial versions. The 1.0.3 / 0.4 trial used `nmxintel=103` and `nmxaccel=4`. Older backups may still reference `HD620Lilu.kext`. If it has been removed, restore a complete personalized EFI without those experimental entries. Keep version checks intact.

[中文](#zh) · [English](#en) · [Windows](#windows) · [安装 U 盘 / USB](#usb) · [系统恢复 / System recovery](#system) · [恢复检查 / Verify](#check) · [README](../README.md)

<a id="zh"></a>
## 中文

**黑屏、卡住或循环重启时，先通过 [Windows](#windows) 或[独立安装 U 盘](#usb)恢复本机 EFI。** 已安装系统驱动时还要检查 [macOS 端](#system)。`EFI/OC-HD620` 也会尝试加载实验驱动，不能用于回退。重新选 macOS 不会自动恢复。

- **旧版直接注入**　OpenCore 在预链接时找不到系统内核集合（SystemKC）中的 `IOGraphicsFamily`，第二项还缺 `IOAcceleratorFamily2`。两项虚表修补都失败，日志均为 `Invalid Parameter`。只读规则插件成功不能证明显卡已切换。
- **新版系统审批**　默认 EFI 仅添加下方四个启动参数，不再注入这两个驱动。系统端从 `/Library/Extensions` 提交两项驱动，交由 macOS 审批并管理辅助内核集合（AuxKC）。离线链接通过，系统是否接受、启动后是否接管仍需分别检查。遇到拒绝时保留系统安全设置。
- **仅安装独立实验目录**　若日常配置未改、也未安装系统驱动，直接从 `EFI/OC/OpenCore.efi` 启动即可。恢复脚本和带有本机标识的备份由本机生成，请勿用仓库占位配置覆盖。保留 `EFI/Microsoft`。
- 只有一块 HD 620，接管失败可能使内外屏都黑屏。候选驱动仅支持外屏镜像。系统级 Metal、照片分析、睡眠唤醒仍未验证。此前也出现过约十秒后返回 OpenCore 的情况。

<a id="en"></a>
## English

**For a black screen, freeze or boot loop, restore the local EFI from [Windows](#windows) or an [independent installer USB](#usb) first.** If the system drivers were installed, also check [macOS recovery](#system). `EFI/OC-HD620` attempts to load the trial drivers too. Selecting macOS again will not roll back the change.

- **Earlier direct injection**  OpenCore could not resolve `IOGraphicsFamily` from the system kernel collection (SystemKC) during prelink. The second driver also lacked `IOAcceleratorFamily2`. Both vtable patches failed with `Invalid Parameter`. The read-only rules plugin can still load independently.
- **Revised system approval trial**  The default EFI adds only the four arguments below. macOS handles approval and the auxiliary kernel collection (AuxKC) for the pair in `/Library/Extensions`. An offline link passed. System acceptance and GPU ownership still require separate checks. Keep security settings intact if macOS declines the request.
- **Standalone folder only**  If the regular configuration is untouched and no system drivers were installed, boot from `EFI/OC/OpenCore.efi`. Restore only the local backup generated for this machine. Avoid repository placeholders and preserve `EFI/Microsoft`.
- Both displays may go dark if the sole HD 620 fails to initialize. The candidate supports external mirroring only. System-wide Metal, Photos analysis, sleep and wake remain unverified. Ten-second returns to OpenCore predate the trial.

### 两版共用的启动参数 · Boot arguments shared by both trials

```text
nmxintel=1 nmxaccel=1 nmxgtawake=2 nmxws=1
```

<a id="windows"></a>
## Windows

新版 `Restore-HD620.cmd` 按本机哈希识别旧版双注入配置和新版仅参数配置。它仅还原 EFI 中的 `config.plist`，无法从 Windows 移除 macOS 驱动或更新 AuxKC。脚本尚未在 Windows 实机验证。

The revised `Restore-HD620.cmd` recognizes both the direct injection and arguments-only configurations by their local hashes. It restores only the EFI `config.plist`. Windows cannot remove the macOS drivers or update the AuxKC. The script has yet to be tested in Windows.

1. 以管理员身份打开**命令提示符（cmd.exe）**。确认 `S:` 空闲后逐行执行。[mountvol /S](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/mountvol) 会挂载 Windows 的 EFI 分区。核对它确实包含本机的 OpenCore 和备份。挂载失败或分区不符就停止。

   Open **Command Prompt (cmd.exe) as administrator**. Use a free drive letter. Run each line separately. Verify that Windows mounted the internal EFI containing this machine’s OpenCore and backup. Stop if the mount fails or the partition differs.

```bat
mountvol S: /S
dir S:\EFI\OC\OpenCore.efi
dir S:\EFI\OC\config-before-HD620Pair.plist
dir S:\EFI\OC\Restore-HD620.cmd
```

2. 运行本机安装时生成的恢复脚本，等待 **`VERIFIED HD620 RESTORED`**，再用 [fc /b](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/fc) 逐字节核对。脚本只替换已识别的实验配置或补回缺失的 `config.plist`。如果已是原配置，脚本只做验证。校验失败时停止，不要手动覆盖。脚本不会自动重启。

   Run the local script, wait for **`VERIFIED HD620 RESTORED`**, then compare the files byte for byte. The script replaces only the recognized trial configuration or a missing `config.plist`. If the original is already in place, it verifies it. Stop if verification fails. The script leaves the computer running.

```bat
S:\EFI\OC\Restore-HD620.cmd
fc /b S:\EFI\OC\config-before-HD620Pair.plist S:\EFI\OC\config.plist
```

<details>
<summary>仅当脚本缺失时手工恢复 · Manual restore only if the script is missing</summary>

确认备份来自本机实验前。先逐行检查前两条输出，当前 `boot-args` 必须包含完整的四项参数，备份里四项都不应出现。确认其余差异仅限旧版两项实验驱动。若配置后来改过、备份不明或有读盘错误，请停止。复制时确认覆盖，最后一行应报告两文件无差异。

Check the local backup predates the trial. Inspect the first two results before copying. All four arguments must appear together in the current `boot-args` and none in the backup. The only other expected differences are the two older injection entries, if present. Stop on unrelated changes, uncertain provenance or read errors. Confirm the overwrite and check that the final comparison reports no differences.

```bat
findstr /l /c:"nmxintel=1 nmxaccel=1 nmxgtawake=2 nmxws=1" S:\EFI\OC\config.plist
findstr /l /c:"nmxintel=" /c:"nmxaccel=" /c:"nmxgtawake=" /c:"nmxws=" S:\EFI\OC\config-before-HD620Pair.plist
```

```bat
copy /b /v /-y S:\EFI\OC\config-before-HD620Pair.plist S:\EFI\OC\config.plist
fc /b S:\EFI\OC\config-before-HD620Pair.plist S:\EFI\OC\config.plist
```

</details>

3. 移除本次挂载的盘符。比对一致并卸载后，按[系统恢复](#system)检查 macOS 端。
   Remove the drive letter you mounted. After a successful comparison and unmount, follow [system recovery](#system).

```bat
mountvol S: /D
```

<a id="usb"></a>
## 安装 U 盘 · Installer USB

使用能独立引导的安装 U 盘，进入“实用工具 → 终端”。执行 `diskutil list`，将 `diskXsY` 替换为内置物理盘上的 EFI 分区，排除 U 盘和 APFS 卷。确认每步成功后再继续。

Boot a known working installer USB and open **Utilities → Terminal**. Run `diskutil list`. Replace `diskXsY` with the internal physical disk’s EFI partition. Exclude the USB disk and APFS volumes. Check each command before proceeding.

```sh
ESP=diskXsY
diskutil info "$ESP"
MOUNT=$(mktemp -d /tmp/BookOneEFI.XXXXXX)
diskutil mount -mountPoint "$MOUNT" "$ESP"
diskutil info "$ESP"
OC="$MOUNT/EFI/OC"
ls -l "$OC/OpenCore.efi" "$OC/config.plist" "$OC/config-before-HD620Pair.plist"
```

核对挂载点、文件和本机备份。仅在默认配置仍为本次实验版本且未另作修改时运行。
Check the mount point, files and backup. Continue only if the current default configuration is the unmodified trial version.

```sh
(
    set -e
    test -n "$MOUNT"
    test "$OC" = "$MOUNT/EFI/OC"
    test -f "$OC/OpenCore.efi"
    cd "$OC"
    backup=config-before-HD620Pair.plist
    test -s "$backup"
    plutil -lint "$backup"
    plutil -lint config.plist
    key=NVRAM.Add.7C436110-AB2A-4BBB-A880-FE41995C9F82.boot-args
    original=$(plutil -extract "$key" raw -o - "$backup")
    current=$(plutil -extract "$key" raw -o - config.plist)
    test -n "$original"
    case "$original" in
        *nmxintel=*|*nmxaccel=*|*nmxgtawake=*|*nmxws=*) exit 1 ;;
    esac
    test "$current" = "$original nmxintel=1 nmxaccel=1 nmxgtawake=2 nmxws=1"
    tmp=$(mktemp ./HD620-restore.XXXXXX)
    cp "$backup" "$tmp"
    cmp "$backup" "$tmp"
    mv -f "$tmp" config.plist
    sync
    cmp "$backup" config.plist
    echo Verified
)
```

卸载本次挂载的分区。只有出现 `Verified` 且卸载成功后，才从内置盘重启。
Unmount the partition. Restart from the internal disk only after seeing `Verified` and a successful unmount.

```sh
diskutil unmount "$ESP"
```

<a id="system"></a>
## 系统恢复 · System recovery

**EFI 还原成功仅撤回启动参数及旧版注入条目。** 下面的系统驱动与 macOS 的 AuxKC 可能仍在。先用日常引导检查。若仍黑屏或循环重启，可尝试[安全模式](https://support.apple.com/zh-cn/guide/mac-help/mh21245/mac)，或从独立安装介质进入恢复环境。

**Restoring EFI removes the trial flags and any earlier injection entries.** The macOS drivers and the AuxKC may still be present. Check normal startup first. If the screen stays dark or the machine keeps restarting, try [Safe Mode](https://support.apple.com/guide/mac-help/mh21245/mac) or Recovery from an independent installer.

| 系统扩展路径 · Installed path | 标识 · Bundle ID |
| --- | --- |
| `/Library/Extensions/KBLI915.kext` | `com.nullmoth.NMXGPU` |
| `/Library/Extensions/KBLAccel.kext` | `com.nullmoth.NMXAccel` |

1. 在恢复环境中先用磁盘工具解锁并确认目标系统的数据卷。检查该卷的 `Library/Extensions`，核对上表两项的 `Contents/Info.plist` 中的 `CFBundleIdentifier`。不要修改恢复环境自身的目录。
2. 如需完整卸载，先备份。仅将已核对的实验包移出目标卷的扩展目录，保留可恢复的副本。通过目标 macOS 的系统工具更新 AuxKC，并在下一次正常启动后复核。不要热卸载正在驱动屏幕的扩展、清空其他扩展或手工覆盖内核集合。若卷、标识或系统工具不匹配，停止操作。请遵守 [macOS 的扩展审批结果](https://support.apple.com/zh-cn/120363)。

1. In Recovery, unlock and identify the target Data volume in Disk Utility. Inspect its `Library/Extensions` and match `CFBundleIdentifier` in each `Contents/Info.plist` to the table. Leave Recovery’s own directories alone.
2. For full removal, back up first. Move only the verified trial bundles out of the target extensions directory and retain recoverable copies. Use the target macOS system tools to update its AuxKC and check again after the next normal boot. Avoid unloading active display drivers, clearing other extensions or manually overwriting kernel collections. Stop if the volume, identifiers or tools differ. Respect [macOS extension approval](https://support.apple.com/en-us/120363).

<a id="check"></a>
## 恢复检查 · Verify recovery

从默认引导进入 macOS 后运行。
Run in macOS after booting from the default loader.

```sh
sysctl -n kern.bootargs
kmutil showloaded | grep -E 'com\.nullmoth\.(NMXGPU|NMXAccel)([ (]|$)'
ioreg -r -c IntelAccelerator -d 1 | grep 'MetalPluginName'
```

应看到 `AppleIntelKBLGraphicsMTLDriver`，启动参数中应没有四项实验参数。若完整卸载后 `kmutil` 仍列出上表任一标识，请复核目标卷的 AuxKC。命令报错时不能判定卸载成功。原配置可能保留只读的 `HD620Lilu`。若仍有实验参数或没有设备输出，先检查实际启动的 EFI。

Expect `AppleIntelKBLGraphicsMTLDriver` and none of the four trial arguments. If `kmutil` still lists either identifier after full removal, recheck the target AuxKC. A command error leaves the result unknown. The read-only `HD620Lilu` rules plugin may remain. If the arguments persist or the device is absent, verify which EFI actually booted.

### 实验启动检查 · Trial boot checks

```sh
ioreg -r -c NMXGPU -d 1 | grep -E 'NMXGPU|KBLAttach|KBLPair'
ioreg -r -c NMXAccel -d 1 | grep -E 'NMXAccel|KBLAccelPublished|KBLPairAck|MetalPluginName'
ls -l /dev/dri
```

核对 `KBLPairAck` 为 0、`KBLAccelPublished` 为真，以及真实的 `renderD*` 字符设备。仍需独立验证 WindowServer 和照片分析。

Check for a zero `KBLPairAck`, a true `KBLAccelPublished` and a real `renderD*` character device. WindowServer and Photos need separate verification.
