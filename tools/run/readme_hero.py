#!/usr/bin/env python3
"""readme_hero.py <folder> <first picture> <out.webp>: the moving picture of the README, from the two takes of film.py of the same moves:
<folder>/console-small (the console's resolution) on the left of the line, <folder>/film-small (4x) on the right. Needs Pillow (the Python
of Xcode has it). The largest quality that stays under 4.85 MB. Writes <out>-look.png too, four of its pictures, to look at."""
import io, math, struct, sys
from PIL import Image, ImageDraw, ImageFont

D, FIRST, OUT = sys.argv[1], int(sys.argv[2]), sys.argv[3]
W, H, N, ACCENT = 760, 570, 150, '#3fa37a'
FONT = ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc', 18, index=1)


def tag(im, text, x, right):
    d = ImageDraw.Draw(im, 'RGBA'); m = d.textlength(text, font=FONT); left = x - m - 24 if right else x
    d.rectangle((left, H - 46, left + m + 24, H - 14), fill=(11, 10, 15, 230)); d.text((left + 12, H - 30), text, font=FONT, fill='#fff', anchor='lm')


pictures = []
for i in range(N):
    n = FIRST + i
    sharp = Image.open(f'{D}/film-small/f{n:04d}.jpg').convert('RGB').resize((W, H), Image.LANCZOS)
    c = Image.open(f'{D}/console-small/f{n:04d}.jpg').convert('RGB')
    c = c.resize((c.width * 4, c.height * 4), Image.NEAREST).resize((W, H), Image.BOX)
    tag(c, 'Console resolution', 14, False); tag(sharp, 'Recompiled, 4x', W - 14, True)
    x = round(W * (.5 + .42 * math.cos(2 * math.pi * i / N))); sharp.paste(c.crop((0, 0, x, H)), (0, 0))
    d = ImageDraw.Draw(sharp); d.rectangle((x - 2, 0, x + 1, H), fill='#fff'); y = H // 2; d.rectangle((x - 15, y - 15, x + 14, y + 14), fill=ACCENT)
    d.polygon([(x - 4, y - 7), (x - 11, y), (x - 4, y + 7)], fill='#0b0a0f'); d.polygon([(x + 4, y - 7), (x + 11, y), (x + 4, y + 7)], fill='#0b0a0f')
    pictures.append(sharp)


def chunk(k, d): return k + struct.pack('<I', len(d)) + d + b'\0' * (len(d) & 1)
def u24(n): return struct.pack('<I', n)[:3]


def whole(quality):          # every picture on its own: nothing is kept from the one before
    body = chunk(b'VP8X', bytes([2, 0, 0, 0]) + u24(W - 1) + u24(H - 1)) + chunk(b'ANIM', b'\0\0\0\xff' + struct.pack('<H', 0))
    for p in pictures:
        m = io.BytesIO(); p.save(m, 'WEBP', quality=quality, method=4); d = m.getvalue(); i = 12; image = b''
        while i < len(d):
            k, n = d[i:i + 4], struct.unpack('<I', d[i + 4:i + 8])[0]; n += n & 1
            if k in (b'VP8 ', b'VP8L', b'ALPH'): image += d[i:i + 8 + n]
            i += 8 + n
        body += chunk(b'ANMF', u24(0) + u24(0) + u24(W - 1) + u24(H - 1) + u24(33) + b'\x02' + image)
    return b'RIFF' + struct.pack('<I', len(body) + 4) + b'WEBP' + body


low, high = 5, 80
while low < high:
    q = (low + high + 1) // 2; data = whole(q); print('quality', q, len(data), flush=True)
    if len(data) <= 4850000: low = q; open(OUT, 'wb').write(data)
    else: high = q - 1
look = Image.new('RGB', (W * 2, H * 2)); im = Image.open(OUT); print('pictures', im.n_frames, 'size', im.size)
for k, i in enumerate((0, 37, 75, 112)): im.seek(i); look.paste(im.convert('RGB'), ((k % 2) * W, (k // 2) * H))
look.resize((W, H)).save(OUT.replace('.webp', '-look.png'))
