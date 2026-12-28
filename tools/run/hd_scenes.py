#!/usr/bin/env python3
"""hd_scenes.py: the texture draws replaced by HD pictures, scene by scene, for docs/hd-coverage.json (rule C29). The counters are the
engine's (applied_draws, draw_queries); each scene is the difference between its two ends. Run tools/run/hd_scenes.sh."""
import json, os, sys
sys.path.insert(0, os.path.join(os.getcwd(), 'tools', 'run'))
from jungle import *

def counts(): h = call('hd_textures'); return h.get('applied_draws', 0), h.get('draw_queries', 0)
scenes = {}; last = counts()
def scene(name, picture_too=True):
    global last
    now = counts(); scenes[name] = [now[0] - last[0], now[1] - last[1]]; last = now
    say(name, scenes[name])
    if picture_too: shot('hd-' + name.replace(' ', '-').replace(',', ''))
info = call('hd_textures'); say('pack:', {k: info.get(k) for k in ('active', 'root', 'replacements')})
if not info.get('active'): fail('the mod did not load its pack')
call('hd_textures', dump=1)      # the names the game asks for: those the pack lacks are what stays original
to_menu(); scene('start and films')
frames(20); press('LEFT', after=90); press('CROSS', after=240); scene('title, ring and passport')
press('RIGHT', after=90); press('CROSS', after=240)
for i in range(16): frames(300); press('CROSS', after=30)
frames(600); scene('films and loading before the Jungle', False)
frames(900); scene('Jungle, standing at the start')
press('SELECT', hold=8, after=60); frames(600); scene('Jungle, inventory')
press('SELECT', hold=8, after=60); frames(120); last = counts()
for keys, n in (('UP', 180), ('LEFT', 30), ('UP', 100), ('R1+UP', 90), ('', 56), ('SQUARE+UP', 30), ('', 60), ('R1+UP', 120), ('TRIANGLE', 10), ('', 60), ('CROSS', 180)):
    put(1, keys); frames(n)
put(1); scene('Jungle, running, jumping and firing')
json.dump(scenes, open(f'{W}/logs/hd-scenes.json', 'w'), indent=1); report(); print('ROUTE OK')
