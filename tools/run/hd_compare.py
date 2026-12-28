#!/usr/bin/env python3
"""hd_compare.py: the Jungle with the HD pack and without, at the same two places: pictures 60 and 150 of the film's take (tools/run/film.py),
played twice from one save state; and the share of the texture draws that the pack replaces. In logs/hd-compare/.
Start (tools/run/hd.sh does it): IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-release <this file>"""
import os, shutil, sys
sys.path.insert(0, os.path.join(os.getcwd(), 'tools', 'run'))
from jungle import *

TAKE = [('', 60), ('UP', 180), ('LEFT', 30), ('UP', 100), ('R1+UP', 90)]          # the start of the film's take
D = f'{W}/logs/hd-compare'; shutil.rmtree(D, ignore_errors=True); os.makedirs(D)

def ask(cmd, **kw):
    r = call(cmd, **kw)
    if not r.get('ok'): fail(f'{cmd}: {r}')
    return r
def state(op):
    ask('savestate', slot=2, op=op); ask('step', frames=2, wait=True); end = time.time() + 20
    while call('savestate_status').get('pending'):
        if time.time() > end: fail(f'state {op} never happened')
        time.sleep(0.05)
def counts():
    r = ask('hd_textures'); return r, (r.get('applied_draws', 0), r.get('draw_queries', 0))
def play(tag):
    n = 0
    for keys, vblanks in TAKE:
        put(1, keys)
        for _ in range(vblanks // 2):
            ask('step', frames=2, wait=True)
            if n in (60, 150): ask('screenshot_hires', path=f'{D}/{tag}-{n}.png')
            n += 1
    put(1)

info = ask('hd_textures', dump=1); say('pack:', {k: info.get(k) for k in ('active', 'root', 'replacements', 'dump')})
to_jungle(); frames(240)
if not call('pause').get('ok'): fail('no pause (PSX_X_DEBUG_PAUSE=1 is missing)')
ask('hd_textures', dump=0); state('save')
_, a = counts(); play('hd'); info, b = counts()
say('HD', {k: v for k, v in info.items() if k not in ('id', 'ok', 'root') and isinstance(v, (bool, int, str))})
drawn = b[1] - a[1]; say(f'texture draws replaced: {b[0] - a[0]} of {drawn} = {100 * (b[0] - a[0]) / max(drawn, 1):.1f} %')
ask('hd_textures', replacements=0); state('load'); _, a = counts(); play('native'); _, b = counts()
say(f'without the pack: {b[0] - a[0]} replaced')
report(); print('ROUTE OK')
