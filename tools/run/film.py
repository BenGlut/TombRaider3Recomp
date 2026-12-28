#!/usr/bin/env python3
"""film.py <folder>: one take of the film in the first level, one picture every second VBlank (30 a second, the pace the game draws), its sound
(sound.wav) and take.txt, in <folder>: frames/f0000.png and up. What is filmed is played once picture by picture, then again from the same save
state at a stretch for the sound.
Start: IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-release tools/run/film.py work/film"""
import os, shutil, sys
sys.path.insert(0, os.path.join(os.getcwd(), 'tools', 'run'))
from jungle import *

# (buttons held, VBlanks): run down to the mud slide, jump over the spike pit at its foot (SQUARE; any start from 44 to 80 VBlanks after the
# walk passes), walk into the next valley; then, short of its own slide, look around (L1), turn back and walk (R1+UP stops at an edge)
TAKE = [('', 60), ('UP', 180), ('LEFT', 30), ('UP', 100), ('R1+UP', 90), ('', 56), ('SQUARE+UP', 30), ('', 60), ('R1+UP', 200),
        ('', 20), ('L1+LEFT', 60), ('L1+RIGHT', 100), ('L1+UP', 40), ('', 40), ('LEFT', 90), ('', 20), ('R1+UP', 100), ('RIGHT', 46),
        ('R1+UP', 80), ('', 30)]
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
# the same take a third time at the resolution of the console, for the picture that compares the two
os.makedirs(f'{D}/console'); r = ask('video_set', internal_resolution=1)
if r.get('applied_internal_resolution') != 1 or r.get('restart_pending'): fail(f'the resolution did not change while running: {r}')
if call('hd_textures').get('active'): ask('hd_textures', replacements=0)          # the console's picture has its own textures
state('load'); again = 0
for keys, n in TAKE:
    put(1, keys)
    for _ in range(n // 2): ask('step', frames=2, wait=True); ask('screenshot_file', path=f'{D}/console/f{again:04d}.png'); again += 1
put(1)
miss = call('dispatch_stats').get('miss_total')
open(f'{D}/take.txt', 'w').write(f'''Tomb Raider III (USA, SLUS-00691), the first level
pictures: {pictures}, one every second VBlank, 30 a second
internal resolution: {os.environ.get('IR', 'native')} (frames/); the same take at the console's resolution in console/
sound: 44100 Hz stereo, {last - first} samples ({(last - first) / 44100:.2f} s), the same buttons played again from the same save state
played by a script, not a person, buttons only
unknown dispatches: {miss}
''')
print(open(f'{D}/take.txt').read())
if miss != 0: fail('code was called that nobody translated')
print('ROUTE OK')
