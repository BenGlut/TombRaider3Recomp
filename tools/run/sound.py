#!/usr/bin/env python3
"""sound.py <take folder>: 30 s of the Jungle's sound in <folder>/sound.wav, the buttons of take.py's route.json and then more running. Needs a
build with the sound history (PSX_DEBUG_TOOLS=ON): a player's program keeps none. Prints the level of each 5 s and where the disc was read.
Start: tools/run/run.sh <kit>/build-measure tools/run/sound.py hero/take-0.2.0"""
import array, json, math, os, sys, wave
sys.path.insert(0, os.path.join(os.getcwd(), 'tools', 'run'))
from jungle import *

D = os.path.abspath(sys.argv[1]); route = json.load(open(f'{D}/route.json'))
def total():
    r = call('audio_wav', path=f'{D}/sound.wav', tap=0, start=-1, count=1)
    if not r.get('ok'): fail(f'audio_wav: {r}')
    return r['tap_total']
to_jungle(); frames(240)
drive = call('cdrom_state'); first = total()
more = [('', 90), ('LEFT', 40), ('UP', 90), ('UP+SQUARE', 40), ('UP', 60), ('RIGHT', 40), ('', 60)]
t = 0
for keys, n in route + more * 3:
    n = min(n, 1800 - t)
    if n <= 0: break
    put(1, keys); frames(n); t += n
put(1); after = call('cdrom_state'); last = total()
r = call('audio_wav', path=f'{D}/sound.wav', tap=0, start=str(first), count=str(min(last - first, 44100 * 30)))
if not r.get('ok'): fail(f'audio_wav: {r}')
w = wave.open(f'{D}/sound.wav'); a = array.array('h', w.readframes(w.getnframes())); seconds = w.getnframes() / w.getframerate(); w.close()
levels = [20 * math.log10(max(math.sqrt(sum(x * x for x in a[i:i + 441000]) / 441000), 1e-9) / 32768) for i in range(0, len(a) - 440999, 441000)]
text = (f'sound.wav: {seconds:.1f} s of the game\'s mix, level per 5 s: ' + ' '.join(f'{v:.0f}' for v in levels) + ' dB\n'
        f'disc: channel {drive.get("filter_channel")} of file {drive.get("filter_file")}, muted {drive.get("muted")}, sectors '
        f'{drive.get("last_sector", {}).get("lba")} to {after.get("last_sector", {}).get("lba")}\n')
print(text); open(f'{D}/take.txt', 'a').write(text)
print('ROUTE OK')
