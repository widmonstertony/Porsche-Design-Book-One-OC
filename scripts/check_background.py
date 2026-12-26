"""Check both OpenCanopy records and the public preview without external packages."""
from pathlib import Path
import struct
import zlib

root = Path(__file__).resolve().parents[1]
path = root / 'EFI/OC/Resources/Image/Acidanthera/GoldenGate/Background.icns'


def check(ok, message):
    if not ok:
        raise ValueError(message)


def check_png(png, width, height):
    check(png[:8] == b'\x89PNG\r\n\x1a\n', 'Missing PNG signature')
    pos, compressed = 8, bytearray()
    while pos < len(png):
        length, key = struct.unpack_from('>I4s', png, pos)
        value = png[pos+8:pos+8+length]
        crc, = struct.unpack_from('>I', png, pos+8+length)
        check(crc == zlib.crc32(key + value), 'Invalid PNG checksum')
        if pos == 8:
            check(key == b'IHDR' and struct.unpack('>IIBBBBB', value) ==
                  (width, height, 8, 2, 0, 0, 0), 'Expected an 8-bit RGB PNG at the picker size')
        if key == b'IDAT':
            compressed.extend(value)
        pos += length + 12
        if key == b'IEND':
            break
    check(key == b'IEND' and not value and pos == len(png), 'Incomplete PNG')
    raw = zlib.decompress(compressed)
    stride = 3 * width + 1
    check(len(raw) == height * stride and max(raw[::stride]) <= 4, 'Invalid PNG rows')


def main():
    data = path.read_bytes()
    check(struct.unpack_from('>4sI', data) == (b'icns', len(data)), 'Bad ICNS header')
    offset = 8
    for scale, tag in [(1, b'ic07'), (2, b'ic13')]:
        kind, size = struct.unpack_from('>4sI', data, offset)
        check(kind == tag and 8 < size <= len(data)-offset, 'Invalid ICNS record')
        png = data[offset+8:offset+size]
        check_png(png, 1600 * scale, 900 * scale)
        if scale == 1:
            check(png == (root / 'docs/BookOne.png').read_bytes(), 'Preview differs from 1x')
        offset += size
    check(offset == len(data), 'Unexpected data after 2x')
    print('Book One background passed at 1600x900 and 3200x1800.')


if __name__ == '__main__':
    main()
