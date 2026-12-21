"""Read-only preflight for the Book One IOHIDFamily fix on an Intel boot collection."""
import argparse
import mmap
import plistlib
import struct
import uuid
from pathlib import Path


def require(value, message):
    if not value:
        raise SystemExit(message)


def commands(data, offset):
    magic, cpu = struct.unpack_from("<II", data, offset)
    require((magic, cpu) == (0xfeedfacf, 0x01000007), "Expected an Intel x86_64 Mach-O")
    count, size = struct.unpack_from("<II", data, offset + 16)
    pos = offset + 32
    end = pos + size
    require(end <= len(data) and count <= size // 8, "Invalid command table")
    for _ in range(count):
        require(pos + 8 <= end, "Truncated load command")
        cmd, length = struct.unpack_from("<II", data, pos)
        require(8 <= length <= end - pos, "Invalid load command size")
        yield cmd, data[pos:pos + length]
        pos += length


def one(items, label):
    values = list(items)
    require(len(values) == 1, f"Expected one {label}, found {len(values)}")
    return values[0]


def inspect(data, patch):
    ident = patch["Identifier"].encode() + b"\0"
    entry = one((c for t, c in commands(data, 0)
                 if t == 0x80000035 and c[32:].startswith(ident)), "IOHIDFamily entry")
    base, offset = struct.unpack_from("<QQ", entry, 8)
    cmds = list(commands(data, offset))
    module = one((uuid.UUID(bytes=c[8:24]) for t, c in cmds if t == 0x1b), "module UUID")
    table = one((c for t, c in cmds if t == 2), "symbol table")
    sym, count, strings, length = struct.unpack_from("<IIII", table, 8)
    require(sym + count * 16 <= len(data) and strings + length <= len(data), "Truncated symbols")
    name = patch["Base"].encode() + b"\0"
    matches = []
    for i in range(count):
        index, kind, _, _, addr = struct.unpack_from("<IBBHQ", data, sym + i * 16)
        start = strings + index
        if (kind & 0x0e) == 0x0e and index + len(name) <= length and data[start:start + len(name)] == name:
            matches.append(addr)
    addr = one(matches, "didTerminate definition")
    n = len(patch["Find"])
    require(n == len(patch["Mask"]) == patch["Limit"] == 112 and patch["Count"] == 1
            and patch["Skip"] == 0, "Review the scope of this patch first")
    positions = []
    for t, c in cmds:
        if t == 0x19:
            vm, _, fileoff, size = struct.unpack_from("<QQQQ", c, 24)
            if vm <= addr and addr + n <= vm + size:
                positions.append(fileoff + addr - vm)
    pos = one(positions, "file mapping")
    require(pos == offset + addr - base, "Unexpected IOHIDFamily layout, review manually")
    raw = data[pos:pos + n]
    require(bytes(v & mask for v, mask in zip(raw, patch["Mask"])) == patch["Find"],
            "IOHIDFamily differs from the tested pattern. Review before updating.")
    print(f"IOHIDFamily {module} matches the {n}-byte masked pattern at didTerminate.")
    print("This checks the input bytes only. Confirm the OS build, OpenCore log and shutdown separately.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path, nargs="?",
                        default=Path("/System/Library/KernelCollections/BootKernelExtensions.kc"))
    args = parser.parse_args()
    cfg = plistlib.loads((Path(__file__).resolve().parents[1] / "EFI/OC/config.plist").read_bytes())
    p = one((k for k in cfg["Kernel"]["Patch"] if k["Enabled"] and
             k["Identifier"] == "com.apple.iokit.IOHIDFamily"), "active IOHIDFamily patch")
    try:
        with args.collection.open("rb") as source, mmap.mmap(source.fileno(), 0, access=mmap.ACCESS_READ) as data:
            inspect(data, p)
    except (OSError, ValueError, struct.error) as err:
        raise SystemExit(f"Cannot verify this collection: {err}")
