# HD 620 启动与恢复 · HD 620 startup and recovery

[中文](#zh) · [English](#en) · [Windows](#windows) · [安装 U 盘 / USB](#usb) · [恢复检查 / Verify](#check) · [README](../README.md)

<a id="zh"></a>
## 中文

**默认引导已启用实验驱动时，保存工作，接上电源，正常重启，在 Porsche 图形菜单照常选 macOS。** 无需进 BIOS 或选择其他 EFI 文件。此模式会持续生效，重新选择同一个 macOS 卷不会回退。

- **黑屏、卡住或循环重启**　进入 Windows Boot Manager，按[Windows 恢复步骤](#windows)恢复默认配置。进不去 Windows 时使用[独立安装 U 盘](#usb)。`EFI/OC-HD620` 也是实验引导，改名或删除它不会撤销默认配置中的驱动。
- **旧版只安装了独立实验目录**　若默认配置从未加入 `KBLI915.kext` 和 `KBLAccel.kext`，直接使用日常的 `EFI/OC/OpenCore.efi`。跳过下面的文件操作。
- 本页适用于本机实验安装。恢复脚本和带有本机标识的配置备份在安装时生成，仓库不提供。请勿用仓库占位配置覆盖本机文件。回退只需恢复配置，保留原有 kext、`EFI/Microsoft` 和 macOS 卷中的配套文件。
- 机器只有一块 HD 620。接管失败可能导致内外屏都黑屏。当前候选只支持外屏镜像，系统级 Metal、照片分析、睡眠唤醒尚未实机验证。此前也出现过约十秒后返回 OpenCore 的情况。启动失败不会自动还原配置。

<a id="en"></a>
## English

**If the trial drivers are enabled in the default loader, save your work, connect AC power, restart and select macOS in the usual Porsche picker.** No firmware menu or separate EFI file is needed. The setting persists across restarts.

- **Black screen, freeze or boot loop**  Use Windows Boot Manager and follow [Windows recovery](#windows). If Windows is unavailable, use an [independent installer USB](#usb). `EFI/OC-HD620` also runs the trial. Renaming or removing it leaves the default configuration unchanged.
- **Older standalone trial only**  If the default configuration never included `KBLI915.kext` and `KBLAccel.kext`, boot through the usual `EFI/OC/OpenCore.efi` and skip the file operations below.
- The local trial installer generates the recovery script and the personalized backup. Both stay off GitHub. Preserve this machine’s identifiers, kexts, `EFI/Microsoft` and macOS companion files. Restore only the local configuration.
- Both displays may go dark if the sole HD 620 fails to initialize. This build supports external mirroring only. System-wide Metal, Photos analysis, sleep and wake remain unverified. Ten-second returns to OpenCore predate the trial. A failed boot does not restore the previous configuration automatically.

<a id="windows"></a>
## Windows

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

确认备份来自本机本次实验前，当前配置有这两个实验驱动条目，备份没有这两个条目。若配置后来改过、备份不明或有读盘错误，请停止。逐行执行，前两行只应在当前配置中匹配。复制时确认覆盖，最后一行应报告两文件无差异。

Confirm the backup belongs to this machine and predates this trial. Only the current configuration should match the two driver names below. Stop on unrelated changes, uncertain provenance or read errors. Run each line separately, confirm the overwrite and check that the final comparison reports no differences.

```bat
findstr /i /l /c:"KBLI915.kext" /c:"KBLAccel.kext" S:\EFI\OC\config.plist
findstr /i /l /c:"KBLI915.kext" /c:"KBLAccel.kext" S:\EFI\OC\config-before-HD620Pair.plist
copy /b /v /-y S:\EFI\OC\config-before-HD620Pair.plist S:\EFI\OC\config.plist
fc /b S:\EFI\OC\config-before-HD620Pair.plist S:\EFI\OC\config.plist
```

</details>

3. 移除本次挂载的盘符。仅在比对一致并卸载后，重新启动进入日常 macOS。
   Remove the drive letter you mounted. Restart into macOS only after a successful comparison and unmount.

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
    for driver in KBLI915.kext KBLAccel.kext; do
        grep -Fq "$driver" config.plist
        if grep -Fq "$driver" "$backup"; then exit 1; fi
    done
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

<a id="check"></a>
## 恢复检查 · Verify recovery

从默认引导进入 macOS 后运行。
Run in macOS after booting from the default loader.

```sh
sysctl -n kern.bootargs
ioreg -r -c IntelAccelerator -d 1 | grep 'MetalPluginName'
```

应看到 `AppleIntelKBLGraphicsMTLDriver`，启动参数中应没有 `nmxintel=1` 和 `nmxaccel=1`。原配置可能保留只读的 `HD620Lilu`。若仍有实验参数或没有设备输出，先检查实际启动的 EFI。

Expect `AppleIntelKBLGraphicsMTLDriver` and no `nmxintel=1` or `nmxaccel=1` in the boot arguments. The read-only `HD620Lilu` rules plugin may remain. If the arguments persist or the device is absent, verify which EFI actually booted.

### 实验启动检查 · Trial boot checks

```sh
ioreg -r -c NMXGPU -d 1 | grep -E 'NMXGPU|KBLAttach|KBLPair'
ioreg -r -c NMXAccel -d 1 | grep -E 'NMXAccel|KBLAccelPublished|KBLPairAck|MetalPluginName'
ls -l /dev/dri
```

核对 `KBLPairAck` 为 0、`KBLAccelPublished` 为真，以及真实的 `renderD*` 字符设备。仍需独立验证 WindowServer 和照片分析。

Check for a zero `KBLPairAck`, a true `KBLAccelPublished` and a real `renderD*` character device. WindowServer and Photos need separate verification.
