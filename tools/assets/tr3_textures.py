"""tr3_textures.py: the textures of Tomb Raider III (PlayStation, 1998), read from the player's own disc. Python 3, standard library only.

A level file (DATA/*.PSX, CUTS/*.PSX) holds, among other things, one block: how many texture pages (u32), the pages of 256 x 256 dots in 16
colours as the game sends them to the video memory (64 x 256 words), how many palettes (u32), the palettes of 16 colours. After the block, in
the level's data, tables of 16-byte records:
  a face of a room or of a model: (u0 v0, palette) (u1 v1, page) (u2 v2, -) (u3 v3, kind); a triangle's fourth pair is empty,
  a sprite:                       (left top right bottom, four s16) (palette, page) (u0 v0 u1 v1)."""
import collections, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xxh3 import xxh3

class Disc:
    """the files of a raw disc image (2352 bytes a sector): a .cue or its data track"""
    def __init__(self, path):
        if path.lower().endswith('.cue'):
            import re
            with open(path, encoding='utf-8', errors='replace') as f: name = re.search(r'FILE\s+"([^"]+)"', f.read())
            if not name: raise ValueError('no data file in ' + path)
            path = os.path.join(os.path.dirname(os.path.abspath(path)), name[1])
        self.f = open(path, 'rb'); top = self.sector(16)
        if top[1:6] != b'CD001': raise ValueError('not a disc image this tool can read: ' + path)
        self.files = {}; self.walk(struct.unpack_from('<I', top, 158)[0], struct.unpack_from('<I', top, 166)[0], '', 0)
    def sector(self, n):
        self.f.seek(n * 2352); s = self.f.read(2352); o = 24 if s[15:16] == b'\x02' else 16
        return s[o:o + 2048]
    def walk(self, lba, size, folder, depth):
        for n in range((size + 2047) // 2048):
            s = self.sector(lba + n); o = 0
            while o + 33 < len(s) and s[o]:
                length, flags = s[o + 32], s[o + 25]; name = s[o + 33:o + 33 + length]
                if name not in (b'\x00', b'\x01'):
                    at, big = struct.unpack_from('<I', s, o + 2)[0], struct.unpack_from('<I', s, o + 10)[0]
                    path = folder + name.decode('ascii', 'replace').split(';')[0]
                    if flags & 2:
                        if depth < 4: self.walk(at, big, path + '/', depth + 1)
                    else: self.files[path] = at, big
                o += s[o]
    def read(self, path):
        lba, size = self.files[path]
        return b''.join(self.sector(lba + n) for n in range((size + 2047) // 2048))[:size]

PAGE = 32768

def candidates(d):
    """every place where the block could start: -> (place, pages, palettes)"""
    for q in range(len(d) - PAGE):
        n = d[q]
        if not (2 <= n <= 32) or d[q + 1] or d[q + 2] or d[q + 3]: continue
        e = q + 4 + n * PAGE
        if e + 4 > len(d) or d[e + 2] or d[e + 3]: continue
        m = struct.unpack_from('<I', d, e)[0]
        if 32 <= m <= 4096 and e + 4 + 32 * m <= len(d): yield q, n, m

def likeness(d, at, m):
    """how like a set of palettes the entries are: the mean step between a palette's colours once sorted by brightness (small for real ones),
    and the share of palettes that are not flat"""
    total = 0; good = 0
    for k in range(min(m, 200)):
        col = [v for v in struct.unpack_from('<16H', d, at + 32 * k) if v & 0x7fff]
        if len(set(col)) < 6: continue
        rgb = sorted(((v & 31, v >> 5 & 31, v >> 10 & 31) for v in col), key=sum)
        total += sum(abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2]) for a, b in zip(rgb, rgb[1:])) / (len(rgb) - 1); good += 1
    return (total / good if good else 99.), good / min(m, 200)

def parts(data):
    """-> (the pages, the palettes, where the level's data starts), or None when this is not a level file"""
    found = []
    for q, n, m in candidates(data):
        step, share = likeness(data, q + 8 + n * PAGE, m)
        if share > .7 and step < 6.0 and m >= 128: found.append((step, q, n, m))      # a level has 170 to 900 palettes; a smaller block
                                                                                  # with smooth palettes is something else (AREA51)
    if not found: return None
    _, q, n, m = min(found); tex = q + 4; clut = tex + n * PAGE + 4; end = clut + m * 32
    return [data[tex + i * PAGE:tex + (i + 1) * PAGE] for i in range(n)], data[clut:end], end

def face(d, o, pages, palettes):
    page, = struct.unpack_from('<H', d, o + 6); clut, = struct.unpack_from('<H', d, o + 2); kind, = struct.unpack_from('<H', d, o + 14)
    if page >= pages or clut >= palettes or kind not in (0, 1, 2, 0xffff): return None
    us = d[o], d[o + 4], d[o + 8], d[o + 12]; vs = d[o + 1], d[o + 5], d[o + 9], d[o + 13]
    if len(set(zip(us[:3], vs[:3]))) < 3: return None
    n = 3 if (us[3], vs[3]) == (0, 0) and min(us[:3]) > 1 else 4      # a triangle's fourth pair is empty
    return page, clut, (min(us[:n]), min(vs[:n]), max(us[:n]), max(vs[:n]))

def sprite(d, o, pages, palettes):
    l, t, r, b, clut, page = struct.unpack_from('<hhhhHH', d, o)
    u0, v0, u1, v1 = d[o + 12:o + 16]
    if page >= pages or clut >= palettes or not (l < r and t < b and u0 < u1 and v0 < v1) or r - l > 1024 or b - t > 1024: return None
    return page, clut, (u0, v0, u1, v1)

def tables(d, start, parse, least, pages, palettes):
    """every record of the runs of at least `least` records that parse: the tables have no fixed place"""
    for phase in range(0, 16, 2):
        run = []
        for o in range(start + phase, len(d) - 15, 16):
            r = parse(d, o, pages, palettes)
            if r: run.append(r)
            else:
                if len(run) >= least: yield from run
                run = []
        if len(run) >= least: yield from run

def levels(disc):
    return sorted(p for p in disc.files if p.upper().startswith(('DATA/', 'CUTS/')) and p.upper().endswith('.PSX'))

def textures(disc, progress=lambda done, total: None, only=None, report=None):
    """-> {name under which the engine asks for it: (width, height, see-through, 15-bit colours)}; a colour of 0 is a hole.
    only: the level files to read (default: all of the disc)"""
    files = only or levels(disc); out = {}; seen = set()
    for i, path in enumerate(files):
        progress(i, len(files)); data = disc.read(path); got = parts(data)
        if not got: continue
        pages, cluts, start = got; before = len(out)
        hashes = ['%016X' % xxh3(p) for p in pages]; words = [struct.unpack('<%dH' % (PAGE // 2), p) for p in pages]
        for parse, least in ((face, 40), (sprite, 12)):
            for page, clut, (u0, v0, u1, v1) in tables(data, start, parse, least, len(pages), len(cluts) // 32):
                x = u0 // 4 * 4; w = (u1 // 4 + 1) * 4 - x; y = v0; h = v1 + 1 - y
                if w < 4 or h < 2: continue
                at = hashes[page], cluts[clut * 32:clut * 32 + 32], x, y, w, h
                if at in seen: continue
                seen.add(at); m = words[page]; pal = struct.unpack_from('<16H', cluts, clut * 32)
                index = [m[(y + j) * 64 + (x + k) // 4] >> ((x + k) % 4 * 4) & 15 for j in range(h) for k in range(w)]
                high = max(index)
                name = 'texupload-P4-%s-%016X-64x256-%d-%d-%dx%d-P0-%d.png' % (hashes[page], xxh3(cluts[clut * 32:clut * 32 + 2 * (high + 1)]), x, y, w, h, high)
                colours = [pal[v] for v in index]      # bit 15 kept: it says see-through (the shadow under Lara), for a see-through face
                see = any(c & 0x8000 for c in colours)
                # "STP4": the engine then takes the picture's alpha as the see-through bit on a see-through face; under "P4" it draws it opaque
                if any(colours): out[name.replace('-P4-', '-STP4-', 1) if see else name] = w, h, see, colours
        if report: report(path, len(pages), len(cluts) // 32, len(out) - before)
    return out

if __name__ == '__main__':          # what the disc holds, level by level: tr3_textures.py <disc.cue> [level files]
    d = Disc(sys.argv[1])
    t = textures(d, only=sys.argv[2:] or None, report=lambda *a: print('%-18s %2d pages %4d palettes %6d new textures' % a, flush=True))
    print(len(t), 'textures in all')
