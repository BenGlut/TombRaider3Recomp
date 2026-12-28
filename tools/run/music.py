#!/usr/bin/env python3
"""music.py: the first level, standing still: 10 s of the CD's sound as the drive gives it (logs/music-cd.wav) and of the game's mix
(logs/music-mix.wav), with where the drive was reading (logs/music.json). level.py then compares them with the same sectors of the disc."""
import json
from jungle import *

to_jungle(); frames(900)
a = call('cdrom_state'); frames(600); b = call('cdrom_state')
for tap, name in ((1, 'cd'), (0, 'mix')):
    r = call('audio_wav', path=f'{W}/logs/music-{name}.wav', tap=tap, start=-1, count=441000)
    if not r.get('ok'): fail(f'audio_wav: {r}')
json.dump({'before': a, 'after': b}, open(f'{W}/logs/music.json', 'w'))
say('drive', {k: (a.get(k), b.get(k)) for k in ('filter_file', 'filter_channel', 'muted', 'reading', 'mode')}, 'sectors', a['last_sector']['lba'], 'to', b['last_sector']['lba'])
report()
print('ROUTE OK')
