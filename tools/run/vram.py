#!/usr/bin/env python3
"""vram.py: to the first level, then the whole video memory (1024 x 512 words) in logs/vram.bin and the 2 MB of memory in logs/ram.bin,
to compare with the disc.
Game data: stays on the owner's computers, never in a commit."""
from jungle import *

def dump(name):
    image = bytearray(1024 * 512 * 2)
    for y in range(0, 512, 128):
        for x in range(0, 1024, 128):
            h = bytes.fromhex(call('vram_peek', x=x, y=y, w=128, h=128)['hex'])
            for row in range(128):                          # words come as 4 hex digits, value first
                line = b''.join(struct.pack('<H', int.from_bytes(h[row * 256 + 2 * i:row * 256 + 2 * i + 2], 'big')) for i in range(128))
                image[((y + row) * 1024 + x) * 2:((y + row) * 1024 + x + 128) * 2] = line
    open(f'{W}/logs/{name}', 'wb').write(image)
    say('video memory written:', name)

to_menu(); frames(20); shot('ring'); dump('vram-menu.bin')
to_jungle()
shot('still'); dump('vram.bin')
open(f'{W}/logs/ram.bin', 'wb').write(b''.join(ram(0x80000000 + a, 4096) for a in range(0, 0x200000, 4096))); say('memory written')
say('HD', {k: v for k, v in call('hd_textures').items() if k not in ('id', 'ok') and isinstance(v, (bool, int, str))})
report()
print('ROUTE OK')
