#!/usr/bin/env python3
"""route_jungle.py: from the start of the game to the first level by the passport, then a few steps; pictures in logs/shots.
Ends with the three figures of report(). Look at the pictures: the route cannot read the name of the level."""
from jungle import *

to_jungle()
for keys, n in (('UP', 90), ('LEFT', 40), ('UP', 120), ('CROSS', 30), ('R1+UP', 120)):
    put(1, keys); frames(n); put(1); frames(30); shot('walk')
say('video', call('vblank_rate')); f0, t0 = frame(), time.time(); frames(600); say(f'{(frame() - f0) / (time.time() - t0):.1f} VBlanks a second in the level')
report()
print('ROUTE OK: now look at logs/shots')
