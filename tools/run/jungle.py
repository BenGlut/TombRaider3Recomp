#!/usr/bin/env python3
"""jungle.py: to_menu() goes to the title ring, to_jungle() goes from the start of the game to the first level by the passport.
The menu is known by its picture: its background is bright and warm at the bottom, unlike the films and the title screen."""
import glob
from steps import *

def look():
    """The picture now, waiting up to 30 s: between two programs of the disc nothing is shown for a while. None when nothing came."""
    p = f'{OUT}/probe.png'
    if os.path.exists(p): os.remove(p)
    picture(p); end = time.time() + 30
    while time.time() < end:
        if os.path.exists(p) and open(p, 'rb').read()[-8:-4] == b'IEND': return pixels(p)
        time.sleep(0.1)
    say('no picture in 30 s')

def loading(p):
    """True while the loading bar is drawn across the bottom of the menu's background: what is pressed then is lost."""
    w, h = struct.unpack('>II', open(f'{OUT}/probe.png', 'rb').read()[16:24])
    at = [(x, y) for y in range(h) for x in range(y * 31 % 97, w, 97)]      # where each sample of pixels() comes from
    bar = [sum(p[3 * i:3 * i + 3]) / 3 for i, (x, y) in enumerate(at) if 0.935 * h <= y < 0.955 * h and 0.15 * w <= x < 0.65 * w]
    return bool(bar) and sum(bar) / len(bar) < 90

def menu(p):
    n = len(p) // 3; low = p[3 * (n * 3 // 4):]; m = len(low) // 3
    r, g, b = (sum(low[i::3]) / m for i in range(3))
    return r > 110 and g > 70 and b > 50 and r > b + 25   # b: the Jungle's HD ground is as warm, with no blue

def to_menu():
    """From the start of the game to the title ring, ready to take presses."""
    for k in range(60):
        p = look()
        if p and menu(p): say('menu reached after', k, 'presses'); break
        press(('START', 'CROSS')[k % 2]); frames(250)
    else: fail('the menu never came')
    for k in range(40):                       # short steps: a menu left alone starts the demonstration
        p = look()
        if p and not loading(p): say('menu ready after', k, 'looks'); break
        frames(30)
    else: fail('the menu stayed loading')
def to_jungle():
    to_menu()
    frames(20); shot('ring')
    press('LEFT', after=90); shot('ring-left')
    press('CROSS', after=240); shot('passport')                # it opens on "Load Game"
    press('RIGHT', after=90); shot('new-game')
    press('CROSS', after=240); shot('chosen')
    for i in range(16):                       # the films and the loading before the level
        frames(300); shot(f'on-{i:02d}'); press('CROSS', after=30)
    frames(600); shot('level'); say('level')

def crystal(p):
    """True when the blue save crystal is the item in front of the inventory ring."""
    w, h = struct.unpack('>II', open(f'{OUT}/probe.png', 'rb').read()[16:24])
    at = [(x, y) for y in range(h) for x in range(y * 31 % 97, w, 97)]
    blue = sum(1 for i, (x, y) in enumerate(at) if 0.43 * w <= x < 0.57 * w and 0.50 * h <= y < 0.76 * h and p[3 * i + 2] > 180 and p[3 * i + 2] - p[3 * i] > 100)
    say('blue samples in front:', blue)
    return blue > 4

def cards():
    """The files saved on the test memory cards: (card file, save name)."""
    found = []
    for path in sorted(p for p in glob.glob(os.environ.get('SAVES', 'saves-test') + '/**/card*.mc*', recursive=True) if os.path.isfile(p)):      # one folder a BIOS
        d = open(path, 'rb').read()
        if d[:2] != b'MC': continue
        for k in range(1, 16):
            entry = d[128 * k:128 * (k + 1)]
            if entry[0] == 0x51: found.append((os.path.basename(path), entry[10:31].split(b'\0')[0].decode('ascii', 'replace')))
    return found
