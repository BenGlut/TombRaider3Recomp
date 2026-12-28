#!/usr/bin/env python3
"""route_load.py: from a new start, load the game saved by route_save.py through the passport of the title ring; pictures in logs/shots."""
from jungle import *

say('cards:', cards())
if not cards(): fail('no save on the card: run route_save.py first')
to_menu()
frames(20); shot('ring')
press('LEFT', after=90); press('CROSS', after=240); shot('passport')       # it opens on "Load Game"
press('CROSS', after=300); shot('card')              # "Load game" from the card, or "Continue"
press('CROSS', after=300); shot('list')              # the saves: level name, "Current Position" first
press('CROSS', after=300); shot('chosen')
for i in range(6): frames(300); shot(f'loading-{i}')
press('SELECT', after=150); shot('loaded-inventory')
report()
print('ROUTE OK: now look at logs/shots')
