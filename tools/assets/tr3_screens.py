"""Read TR3's headerless method-2 screens and the TIM pictures in MENU.FF.

Only disc reads: decoded pictures are returned to the pack builder, never written here.
The US game's decoder is at 0x80065840; 0x800654E4 uploads lines 8..247.
"""
import struct
from xxh3 import xxh3


def unpack(data, limit=512 * 256 * 2):
    """Decode the unkeyed, headerless method-2 stream, including its end marker.

    This format has no size or checksum. Bound every read and output, reject an
    invalid back-reference, and let the caller check the decoded screen size.
    """
    at = bits = left = 0
    out = bytearray()

    def byte():
        nonlocal at
        if at >= len(data):
            raise ValueError('screen stream ends too early')
        value = data[at]
        at += 1
        return value

    def bit(n=1):
        nonlocal bits, left
        value = 0
        for _ in range(n):
            if not left:
                bits, left = byte(), 8
            left -= 1
            value = value << 1 | (bits >> left & 1)
        return value

    def offset():
        high = 0
        if bit():
            high = bit()
            if bit():
                high = (high << 1 | bit()) | 4
                if not bit():
                    high = high << 1 | bit()
            elif not high:
                high = bit() + 2
        return (high << 8 | byte()) + 1

    def copy(count, back):
        if back > len(out):
            raise ValueError('screen copy precedes output')
        if len(out) + count > limit:
            raise ValueError('screen exceeds output limit')
        for _ in range(count):
            out.append(out[-back])

    if bit(2):
        raise ValueError('unsupported screen flags')
    while True:
        if not bit():
            if len(out) >= limit:
                raise ValueError('screen exceeds output limit')
            out.append(byte())
        elif bit():
            if not bit():
                copy(2, byte() + 1)
                continue
            count = 3
            if bit():
                count = byte() + 8
                if count == 8:
                    if not bit():
                        return bytes(out)
                    continue
            copy(count, offset())
        else:
            count = bit() + 4
            if bit():
                count = ((count - 1) << 1) + bit()
            if count != 9:
                copy(count, offset())
            else:
                count = (bit(4) << 2) + 12
                if len(out) + count > limit:
                    raise ValueError('screen exceeds output limit')
                out.extend(byte() for _ in range(count))


def c16(pixels, width, height, x=512, opaque=False):
    """Exact upload hash; whole picture and parts starting at texture pages.

    Opaque full screens may ignore bit 15 explicitly. Unknown menu draw modes
    keep it, with C16 and STC16 names so the engine selects the primitive's mode.
    Hash raw pixels and keep their exact colours before making any page crops.
    """
    if len(pixels) != width * height * 2:
        raise ValueError('C16 picture size does not match rectangle')
    colours = list(struct.unpack('<%dH' % (width * height), pixels))
    if opaque:
        colours = [0 if not c else c & 0x7fff or 0x8000 for c in colours]
    stp = not opaque and any(c & 0x8000 for c in colours)
    name = 'texupload-%%s-%016X-%dx%d-%%d-0-%%dx%d.png' % (
        xxh3(pixels), width, height, height)
    pieces = [(0, width)] + [(first, min(first + 256, width) - first)
                            for first in range(256 - x % 256, width, 256)]
    for first, length in pieces:
        part = colours if first == 0 else [c for y in range(height)
                for c in colours[y * width + first:y * width + first + length]]
        yield name % ('C16', first, length), (length, height, False, part)
        if stp:
            yield name % ('STC16', first, length), (length, height, True, part)


def menu_entries(data):
    """The FF directory: count, then 32-byte names, sector count and start sector."""
    if len(data) < 4:
        raise ValueError('short menu directory')
    count, = struct.unpack_from('<I', data)
    if count > 128 or 4 + 40 * count > len(data):
        raise ValueError('invalid menu directory')
    for i in range(count):
        name, sectors, start = struct.unpack_from('<32sII', data, 4 + 40 * i)
        if not sectors or start * 2048 < 4 + 40 * count or (start + sectors) * 2048 > len(data):
            raise ValueError('menu entry outside archive')
        yield name.split(b'\0')[0].decode('ascii'), data[start * 2048:(start + sectors) * 2048]


def menu_tim(data):
    """Read consecutive TIM pictures; leave BS video chunks untouched."""
    at = 0
    while at + 8 <= len(data) and data[at:at + 4] == b'\x10\0\0\0':
        flags, = struct.unpack_from('<I', data, at + 4)
        pos = at + 8
        palette = None
        if flags & 8:
            if pos + 12 > len(data):
                raise ValueError('short TIM palette header')
            size, _, _, w, h = struct.unpack_from('<I4H', data, pos)
            if size != 12 + w * h * 2 or pos + size > len(data):
                raise ValueError('invalid TIM palette')
            palette = data[pos + 12:pos + size]
            pos += size
        if pos + 12 > len(data):
            raise ValueError('short TIM image header')
        size, x, y, w, h = struct.unpack_from('<I4H', data, pos)
        if not w or not h or size != 12 + w * h * 2 or pos + size > len(data):
            raise ValueError('invalid TIM image')
        pixels = data[pos + 12:pos + size]
        if flags == 2:
            yield from c16(pixels, w, h, x)
        elif flags == 9 and palette is not None and len(palette) == 512:
            high = max(pixels)
            pal = struct.unpack('<256H', palette)
            colours = [pal[i] for i in pixels]
            semi = any(c & 0x8000 for c in colours)
            name = 'texupload-%s-%016X-%016X-%dx%d-0-0-%dx%d-P0-%d.png' % (
                'STP8' if semi else 'P8', xxh3(pixels), xxh3(palette[:2 * (high + 1)]), w, h, w * 2, h, high)
            yield name, (w * 2, h, semi, colours)
        at = pos + size


# The current USA disc's title, legal and loading screens (inventory checked).
# Credits and ending artwork are deferred, as is every MENU.FF picture.
SCREENS_03 = frozenset({
    'PIX/INITLOAD.RAW', 'PIX/HOUSE.RAW', 'PIX/INDIA.RAW',
    'PIX/LONDON.RAW', 'PIX/NEVADA.RAW', 'PIX/SOUTHPAC.RAW',
    'PIX/ANTARC.RAW', 'PIXUS/TITLEUS.RAW', 'PIXUS/LEGALUS.RAW',
})


def pictures(disc, only=None, report=None):
    """Only the release's title/legal/loading allowlist, even with exact selection."""
    out = {}
    for path in sorted(disc.files):
        if only is not None and path not in only:
            continue
        if path in SCREENS_03:
            data = unpack(disc.read(path))
            if len(data) != 512 * 256 * 2:
                raise ValueError('unexpected decoded screen size: ' + path)
            out.update(c16(data[8 * 1024:248 * 1024], 512, 240, opaque=True))
            if report:
                report(path, len(data))
    return out
