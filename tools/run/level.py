#!/usr/bin/env python3
"""level.py <disc.bin> <folder with music.json, music-cd.wav, music-mix.wav>: the level of the CD sound of the run against the level of the
same XA sectors decoded here from the disc. Python 3, standard library only."""
import array, json, math, struct, sys, wave

def xa(raw, state):
    """one Mode 2 Form 2 audio sector -> (left, right, rate)"""
    coding = raw[19]; stereo = coding & 3 == 1; rate = 18900 if coding & 0x0c else 37800
    k = ((0, 0), (60, 0), (115, -52), (98, -55), (122, -60)); out = ([], [])
    for g in range(18):
        group = raw[24 + g * 128:24 + g * 128 + 128]
        for block in range(4):
            for half in range(2):
                p = group[4 + block * 2 + half]; shift = p & 15; f0, f1 = k[(p >> 4) & 3]; ch = half if stereo else 0; s1, s2 = state[ch]
                for i in range(28):
                    n = (group[16 + i * 4 + block] >> (half * 4)) & 15
                    s = ((n - 16 if n > 7 else n) << 12) >> shift
                    s = max(-32768, min(32767, s + ((s1 * f0 + s2 * f1 + 32) >> 6))); out[ch].append(s); s2, s1 = s1, s
                state[ch] = (s1, s2)
    return out[0], out[1] if stereo else out[0], rate

def rms(v): return math.sqrt(sum(x * x for x in v) / max(len(v), 1))
def db(x): return 20 * math.log10(max(x, 1e-9) / 32768)
def read(path):
    w = wave.open(path); a = array.array('h', w.readframes(w.getnframes())); w.close(); return a

disc, folder = sys.argv[1], sys.argv[2]
j = json.load(open(f'{folder}/music.json')); a, b = j['before'], j['after']
ff, fc = a['filter_file'], a['filter_channel']
first, last = a['last_sector']['lba'], b['last_sector']['lba']
print(f'drive: sector {first} to {last}, file {ff} channel {fc}, muted {a["muted"]}')
f = open(disc, 'rb'); state = [(0, 0), (0, 0)]; pcm = []; rate = 0
for lba in range(first - 64, last + 64):
    if lba < 0: continue
    f.seek(lba * 2352); raw = f.read(2352)
    if len(raw) < 2352 or raw[16] != ff or raw[17] != fc or not raw[18] & 4: continue
    l, r, rate = xa(raw, state); pcm += [v for pair in zip(l, r) for v in pair]
if not pcm: sys.exit('FAILED: no audio sector of that file and channel there')
cd, mix = read(f'{folder}/music-cd.wav'), read(f'{folder}/music-mix.wav')
print(f'disc ({rate} Hz, {len(pcm) / 2 / rate:.1f} s): {db(rms(pcm)):.1f} dBFS')
print(f'CD input of the run ({len(cd) / 2 / 44100:.1f} s): {db(rms(cd)):.1f} dBFS; game mix: {db(rms(mix)):.1f} dBFS; peak of the mix {max(map(abs, mix))}')
