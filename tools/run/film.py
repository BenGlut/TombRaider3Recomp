#!/usr/bin/env python3
"""film.py <folder>: one take of the film in the first level, one picture every second VBlank (30 a second, the pace the game draws), its sound
(sound.wav) and take.txt, in <folder>: frames/f0000.png and up. What is filmed is played once picture by picture, then again from the same save
state at a stretch for the sound.
Start: IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-release tools/run/film.py work/film"""
import shutil, sys
from jungle import *

# (buttons held, VBlanks). R1+UP walks: a walking Lara stops at an edge, so a script cannot throw her into a pit.
TAKE = [('', 60), ('R1+UP', 200), ('LEFT', 45), ('R1+UP', 160), ('TRIANGLE', 8), ('', 60), ('CROSS', 70), ('', 30), ('RIGHT', 60),
        ('CROSS', 50), ('', 30), ('TRIANGLE', 8), ('', 50), ('R1+UP', 200), ('SQUARE', 8), ('', 70), ('RIGHT', 90), ('R1+UP', 200),
        ('CIRCLE', 10), ('', 80), ('R1+UP', 220), ('LEFT', 60), ('R1+UP', 140), ('', 60)]
D = os.path.abspath(sys.argv[1]); shutil.rmtree(D, ignore_errors=True); os.makedirs(f'{D}/frames')

def ask(cmd, **kw):
    r = call(cmd, **kw)
    if not r.get('ok'): fail(f'{cmd}: {r}')
    return r
def state(op):
    ask('savestate', slot=2, op=op); ask('step', frames=2, wait=True); end = time.time() + 20
    while call('savestate_status').get('pending'):
        if time.time() > end: fail(f'state {op} never happened')
        time.sleep(0.05)
def tap(): return ask('audio_wav', path=f'{W}/logs/one.wav', tap=0, start=-1, count=1)['tap_total']

to_jungle(); frames(240)
r = call('pause')
if not r.get('ok'): fail(f'no pause (PSX_X_DEBUG_PAUSE=1 is missing): {r}')
state('save'); pictures = 0
for keys, n in TAKE:
    put(1, keys)
    for _ in range(n // 2):
        ask('step', frames=2, wait=True); ask('screenshot_hires', path=f'{D}/frames/f{pictures:04d}.png'); pictures += 1
    say(f'picture {pictures}: held {keys or "nothing"}')
state('load'); first = tap()
for keys, n in TAKE: put(1, keys); ask('step', frames=n // 2 * 2, wait=True)
last = tap(); ask('audio_wav', path=f'{D}/sound.wav', tap=0, start=str(first), count=str(last - first)); put(1)
miss = call('dispatch_stats').get('miss_total')
open(f'{D}/take.txt', 'w').write(f'''Tomb Raider III (USA, SLUS-00691), the first level
pictures: {pictures}, one every second VBlank, 30 a second
internal resolution: {os.environ.get('IR', 'native')}
sound: 44100 Hz stereo, {last - first} samples ({(last - first) / 44100:.2f} s), the same buttons played again from the same save state
played by a script, not a person, buttons only
unknown dispatches: {miss}
''')
print(open(f'{D}/take.txt').read())
if miss != 0: fail('code was called that nobody translated')
print('ROUTE OK')
