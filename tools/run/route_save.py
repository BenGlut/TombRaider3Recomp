#!/usr/bin/env python3
"""route_save.py: New Game, then save in the first level with the save crystal Lara starts with; pictures in logs/shots.
Start with no card in saves-test, then run route_load.py: the two together prove a save survives a restart."""
from jungle import *

say('cards before:', cards())
to_jungle()
press('SELECT', after=150); shot('inventory')
for k in range(10):
    p = look()
    if p and crystal(p): break
    press('RIGHT', after=90)
else: fail('the save crystal is not in the inventory')
shot('crystal')
press('CROSS', after=240); shot('dialog')            # "Save game" or "Continue"
press('CROSS', after=240); shot('sure')              # "Are you sure?" starts on "No"
press('UP', after=60); shot('yes')
press('CROSS', after=360); shot('save-0')
for i in range(1, 4): press('CROSS', after=300); shot(f'save-{i}')
frames(600); shot('after-save')
say('cards after:', cards())
report()
if not cards(): fail('nothing was saved on the card')
print('ROUTE OK: now look at logs/shots')
