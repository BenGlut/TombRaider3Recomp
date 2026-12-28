#!/usr/bin/env python3
"""route_end.py: the first level, then its end by the game's own level-skip buttons (published for the PlayStation game: L2 R2 L2 L2 R2 L2 R2 L2
R2 L2 L2 L2 L2 R2 L2 R2 R2 R2 R2 L2, during play), the statistics screen, and the next level. The level is NOT played through: only the game's
way from a finished level to the next is exercised. Pictures in logs/shots."""
from jungle import *

to_jungle()
for k in 'L2 R2 L2 L2 R2 L2 R2 L2 R2 L2 L2 L2 L2 R2 L2 R2 R2 R2 R2 L2'.split(): press(k, hold=4, after=4)
for i in range(30):                          # statistics, loading, films between two levels: CROSS goes on
    frames(150); shot(f'end-{i:02d}')
    if i % 2: press('CROSS', after=20)
frames(600)
for keys, n in (('UP', 60), ('LEFT', 30), ('UP', 60)): put(1, keys); frames(n); put(1); frames(30); shot('next')
report()
print('ROUTE OK: now look at logs/shots for the statistics screen and the next level')
