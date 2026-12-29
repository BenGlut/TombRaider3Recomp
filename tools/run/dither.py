#!/usr/bin/env python3
"""dither.py: the same picture of the Jungle in the three dithering modes (0 off, 1 the console's grid, 2 fine), to choose [video] dithering.
Start: IR=4x tools/run/run.sh build-release tools/run/dither.py"""
from jungle import *

to_jungle(); put(1, 'UP'); frames(90); put(1); frames(240)        # a few steps, then Lara and the camera stand
for mode in (0, 1, 2):
    r = call('dithering', mode=mode); frames(8)
    if not r.get('ok'): fail(f'dithering {mode}: {r}')
    say('dithering', r.get('mode'), shot(f'dither-{mode}'))
