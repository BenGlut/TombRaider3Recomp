#!/usr/bin/env python3
"""soak.py <minutes>: the first level at normal speed for <minutes>: a new game, a save state at its start, then random moves with the pad.
Lara dead, or stuck for 30 s: that state is loaded (rule C98: only play counts). PLAYED = the time she was alive and moving or turning; the
last line says it, with the deaths. The gaps and the time of a load are counted apart. Every half minute: VBlanks a second (60 on this NTSC disc), sound gaps, dropped samples, unknown
code, code run by the interpreter, the game's memory. Fails on a stop, under 59 VBlanks a second, a sound gap, unknown code, or a sound device
that did not take as much sound as the run lasted (without that, "no gap" says nothing).
SAMPLES=<file>: also one line a second, for the pack of HD pictures (hd_decode.sh): what was decoded, sent to the card and composed.
Start: SOUND=real PLAYER_VIDEO=1 tools/run/run.sh build-release tools/run/soak.py 30"""
import os, random, struct, subprocess, sys, time
from jungle import *

MINUTES = float(sys.argv[1] if len(sys.argv) > 1 else 30); random.seed(1998)
def count():
    a = call('audio_stats'); o = a.get('out', {}); mix, host = a['taps'][0], a['taps'][-1]
    if o.get('active') != 1 or o.get('mode') != 'bridge-pull': fail(f'the sound output cannot be counted: {o}')
    return o.get('underruns', 0), o.get('overflow_drops', 0), mix['audible'], host['frames'] / host['rate'], o
def memory():
    pid = subprocess.check_output(['lsof', '-t', '-iTCP:4478', '-sTCP:LISTEN'], text=True).split()[0]
    return int(subprocess.check_output(['ps', '-o', 'rss=', '-p', pid], text=True)) // 1024

HD = ('decoded_images', 'decode_evictions', 'gl_uploads', 'gl_evictions', 'composition_builds', 'composition_pixels')
# as they stand (the last two: asked for since the line before); 0 on an engine without them
HELD = ('composition_kept', 'composition_bytes', 'composition_dropped', 'composition_used', 'composition_used_bytes')
log = open(os.environ['SAMPLES'], 'w') if os.environ.get('SAMPLES') else None
def reading(): a, h = count(), call('hd_textures'); return time.time(), frame(), [a[0], a[1]] + [h[k] for k in HD], [h.get(k, 0) for k in HELD]
def sample():
    global before
    now = reading(); d = now[0] - before[0]
    print(f'{now[0] - t0:6.1f} {(now[1] - before[1]) / d:6.2f} ' + ' '.join([str(b - a) for a, b in zip(before[2], now[2])] + [str(v) for v in now[3]]), file=log, flush=True)
    before = now
# the Jungle's Lara (first level of SLUS-00691): hit points, then x, y, z (found in RAM dumps: 1000 unhurt, -1 dead)
HP = 0x801D343A
def health(): v = u16(HP); return v - 65536 if v > 32767 else v
def place(): return struct.unpack('<iii', ram(HP + 0x1E, 12))
def state(op):
    r = call('savestate', op=op, slot=3)
    if not r.get('ok'): fail(f'savestate {op}: {r}')
    for k in range(20):
        frames(15); s = call('savestate_status')
        if not s.get('pending') and s.get('last_op') == op: break
    if not s.get('last_ok'): fail(f'savestate {op} was refused: {s}')
def restart(why):
    """Loads the start of the level. Not play: its time and its gaps are taken out of the half minute, and counted apart."""
    global s0, s1, f1, last, loadgaps
    a, t, f = count(), time.time(), frame()
    state('load'); put(1); frames(30)
    b = count(); gaps, drops = b[0] - a[0], b[1] - a[1]; loadgaps += gaps
    s0 = (s0[0] + gaps,) + s0[1:]; s1 = (s1[0] + gaps, s1[1] + drops) + s1[2:]
    f1 += frame() - f; last += time.time() - t
    say(f'start of the level loaded: {why}')
    if log: print(f'# load: {why}', file=log)
def wait(n):
    while n > 0:
        k = min(n, 30) if log else n; frames(k); n -= k
        if log and time.time() - before[0] >= 1: sample()

# (buttons, frames, weight): run, running jump, turns, back hop, roll, walk, weapons out, action or fire, nothing
MOVES = [('UP', 80, 6), ('UP+SQUARE', 60, 4), ('LEFT', 30, 3), ('RIGHT', 30, 3), ('DOWN', 30, 1), ('SQUARE', 20, 2),
         ('CIRCLE', 15, 1), ('R1+UP', 80, 2), ('TRIANGLE', 8, 1), ('CROSS', 30, 3), ('', 100, 2)]
def begin():
    to_jungle()
    if health() != 1000: fail(f'no Lara of {HP:#x} at the start of the level: {health()}')
    state('save')
begin()
if log:
    print('seconds vblanks/s underruns dropped ' + ' '.join(HD + HELD), file=log)
    before = reading(); print('totals at the start: ' + ' '.join(map(str, before[2])), file=log, flush=True)
t0 = last = time.time(); f0 = f1 = frame(); s0 = s1 = count(); bad = []; n = 0; slowest = 99; games = 1
played = 0; deaths = stuck = loadgaps = 0; anchor = (place(), t0)
while time.time() - t0 < MINUTES * 60:
    keys, long, _ = random.choices(MOVES, [m[2] for m in MOVES])[0]
    t, p0 = time.time(), place()
    put(1, keys); wait(int(long * random.uniform(.6, 1.6))); put(1); wait(8)
    p1 = place()
    if health() <= 0:
        deaths += 1; restart(f'death {deaths}'); anchor = (place(), time.time()); continue
    if sum(abs(x - y) for x, y in zip(p0, p1)) > 32 or keys in ('LEFT', 'RIGHT'): played += time.time() - t
    if sum(abs(x - y) for x, y in zip(anchor[0], p1)) > 1024: anchor = (p1, time.time())
    elif time.time() - anchor[1] > 30:
        stuck += 1; restart(f'stuck {stuck}'); anchor = (place(), time.time()); continue
    now = time.time()
    if now - last < 30: continue
    f, s, d = frame(), count(), call('dispatch_stats'); v = (f - f1) / (now - last); slowest = min(slowest, v); n += 1
    print(f'{time.strftime("%T")} {now - t0:6.0f} s  {v:5.2f} VBlanks a second  underruns {s[0] - s1[0]}  dropped {s[1] - s1[1]}  '
          f'heard {(s[2] - s1[2]) / 44100:5.1f} s  unknown {d["miss_total"]}  interpreted {call("dirty_ram_stats").get("insns_run")}  '
          f'{memory()} MB  game {games}', flush=True)
    if v < 59: bad.append(f'{v:.1f} VBlanks a second at {now - t0:.0f} s')
    if s[0] != s1[0]: bad.append(f'{s[0] - s1[0]} sound underruns before {now - t0:.0f} s')
    if d['miss_total']: bad.append('unknown code')
    if n % 2 == 0: shot(f'soak-{n // 2:02d}')
    p = look()
    if p and menu(p):          # the title ring: Lara died and the game went back. A new game.
        games += 1; say('back at the title: new game', games); begin()
    last, f1, s1 = time.time(), frame(), count()
d = time.time() - t0; end = count(); heard = (end[2] - s0[2]) / 44100; taken = end[3] - s0[3]
if not heard: bad.append('no sound in the whole run')
if not 0.95 <= taken / d <= 1.02: bad.append(f'the sound device took {taken:.0f} s of sound in {d:.0f} s: gaps cannot be told from this run')
print(f'{d / 60:.1f} minutes, {(frame() - f0) / d:.2f} VBlanks a second, slowest half minute {slowest:.2f}, {games} games, '
      f'sound heard {heard:.0f} s, taken by the device {taken:.0f} s of {d:.0f}, sound gaps {end[0] - s0[0]}')
print(f'PLAYED: {played / 60:.1f} of {d / 60:.1f} minutes, {deaths} deaths, heard {heard:.0f} s; {stuck} loads when stuck, '
      f'{loadgaps} sound gaps in the loads')
report()
sys.exit('FAILED: ' + '; '.join(bad[:10]) if bad else 0)
