#!/usr/bin/env python3
"""stills.py <route.py>: play a route and keep, beside each of its pictures, the same picture at the internal resolution the game is drawing
at (work/stills/<route>-<number>-<name>.png): the pictures of the README are picked from these.
Start: IR=4x tools/run/run.sh build-release tools/run/stills.py route_save.py"""
import os, runpy, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import steps

ROUTE = sys.argv[1][6:-3]
OUT = f'{steps.W}/work/stills'; os.makedirs(OUT, exist_ok=True); plain = steps.shot
def shot(name):
    p = plain(name)
    r = steps.call('screenshot_hires', path=f'{OUT}/{ROUTE}-{os.path.basename(p)}')
    if not r.get('ok'): print(f'no large picture of {name}: {r.get("error")}')
    return p
steps.shot = shot
runpy.run_path(f'{HERE}/{sys.argv[1]}')
