#!/usr/bin/env python3
"""take.py <folder> search | take.py <folder> <route.json>: the film of a release, from a kit with its HD pack on.
An HD picture is replaced when the game sends it to the video memory, and this pack's replacements do not come back with a save state (rule C24):
so the state is saved on the menu, before New Game, and each pass plays the same presses from it, through the films and the level's loading.
search: routes from the start of the Jungle along loops of points by the walls, steered by Lara's place and heading; their sheets and, in
$RUN_OUT/candidates.json, their buttons. With a route: it is played twice, HD textures with dithering off (hd/), then the original pictures with the console's
dithering (original/), 4x, 1920x1080 cut out of the 4:3 picture without stretching, one JPEG every second VBlank, the first second of the route
left out; then the cut scene at the end of the level in HD (cut/), reached by the console's level skip. Writes route.json and take.txt.
Start: IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh <kit>/build-release tools/run/take.py hero/take-0.2.0 search"""
import concurrent.futures, json, math, os, shutil, struct, subprocess, sys, time, zlib
sys.path.insert(0, os.path.join(os.getcwd(), 'tools', 'run'))
from jungle import *

D = os.path.abspath(sys.argv[1]); WHAT = sys.argv[2]
OUT_ = os.environ.get('RUN_OUT') or f'{W}/logs/take'; os.makedirs(OUT_, exist_ok=True)
SKIP, PICTURES = 60, 450                      # VBlanks left out after the load; pictures of the take (15 s)
END = SKIP + 2 * PICTURES
HP = 0x801D343A                               # the Jungle's Lara: hit points, then x, y, z at +0x1E
def health(): v = u16(HP); return v - 65536 if v > 32767 else v
def place(): return struct.unpack('<iii', ram(HP + 0x1E, 12))
def ask(cmd, **kw):
    r = call(cmd, **kw)
    if not r.get('ok'): fail(f'{cmd}: {r}')
    return r
def state(op, slot=2):
    ask('savestate', slot=slot, op=op); ask('step', frames=2, wait=True); end = time.time() + 20
    while call('savestate_status').get('pending'):
        if time.time() > end: fail(f'state {op} never happened')
        time.sleep(0.05)
def step(n):
    while n > 0: ask('step', frames=min(n, 100), wait=True); n -= 100
def tap_keys(keys, after): put(1, keys); step(6); put(1); step(after)
def to_level():
    """From the passport opened on New Game (slot 2) to the Jungle's first second, by step counts only: the same every time."""
    state('load')
    tap_keys('CROSS', 240)
    for _ in range(16): step(300); tap_keys('CROSS', 30)
    step(840)
def steps(route):
    """(VBlanks since the load, buttons) for every second VBlank of a route."""
    t = 0
    for keys, n in route:
        put(1, keys)
        for _ in range(n // 2): ask('step', frames=2, wait=True); t += 2; yield t
    put(1)

def decode(path):
    d = open(path, 'rb').read(); i, z = 8, b''
    while i < len(d):
        n, k = struct.unpack('>I4s', d[i:i + 8])
        if k == b'IHDR': w, h, _, kind = struct.unpack('>IIBB', d[i + 8:i + 18])
        if k == b'IDAT': z += d[i + 8:i + 8 + n]
        i += 12 + n
    px = 3 if kind == 2 else 4; raw = zlib.decompress(z); line = w * px; rows = []; prev = bytearray(line)
    for y in range(h):
        f = raw[y * (line + 1)]; row = bytearray(raw[y * (line + 1) + 1:(y + 1) * (line + 1)])
        for x in range(line):
            a = row[x - px] if x >= px else 0; b = prev[x]; c = prev[x - px] if x >= px else 0
            if f == 1: row[x] = (row[x] + a) & 255
            elif f == 2: row[x] = (row[x] + b) & 255
            elif f == 3: row[x] = (row[x] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c; pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                row[x] = (row[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(bytes(row[j] for x in range(w) for j in range(x * px, x * px + 3))); prev = row
    return w, h, rows
def sheet(files, path, cols=5):
    """A contact sheet of the pictures, 320x180 each."""
    def tile(f):
        t = f'{path}.{os.path.basename(f)}.png'
        subprocess.run(['sips', '-z', '180', '320', '-s', 'format', 'png', f, '--out', t], capture_output=True, check=True)
        v = decode(t); os.remove(t); return v
    with concurrent.futures.ThreadPoolExecutor(6) as pool: tiles = list(pool.map(tile, files))
    w, h = tiles[0][0], tiles[0][1]; lines = (len(tiles) + cols - 1) // cols; out = bytearray()
    for l in range(lines):
        for y in range(h):
            out.append(0)
            for c in range(cols):
                k = l * cols + c; out += tiles[k][2][y] if k < len(tiles) else bytes(w * 3)
    def chunk(k, v): return struct.pack('>I', len(v)) + k + v + struct.pack('>I', zlib.crc32(k + v))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w * cols, h * lines, 8, 2, 0, 0, 0)) +
                           chunk(b'IDAT', zlib.compress(bytes(out), 6)) + chunk(b'IEND', b''))

def wide(png, jpg):
    """The 2048x960 picture of the 512x240 game at 4x, shown 4:3 (1920x1440), cut to 1920x1080 a little below the middle."""
    t = png[:-4] + '.wide.png'; end = time.time() + 20          # the game writes a picture with its next one
    while not (os.path.exists(png) and open(png, 'rb').read()[-8:-4] == b'IEND'):
        if time.time() > end: raise RuntimeError(f'no picture {png}')
        time.sleep(0.05)
    subprocess.run(['sips', '-z', '1440', '1920', png, '--out', t], capture_output=True, check=True)
    subprocess.run(['sips', '-c', '1080', '1920', '--cropOffset', '270', '0', '-s', 'format', 'jpeg', '-s', 'formatOptions', '95', t, '--out', jpg],
                   capture_output=True, check=True)
    os.remove(t); os.remove(png)
def convert(pairs):
    with concurrent.futures.ThreadPoolExecutor(8) as pool: list(pool.map(lambda p: wide(*p), pairs))

def heading(): return u16(HP + 0x2C)         # 65536 to a turn; 0 looks along +z, a quarter along +x
def turned(a, b): return (a - b + 32768) % 65536 - 32768

def drive(points, sign):
    """From the level's start (slot 3), UP held and LEFT or RIGHT toward the next point, round and round. The buttons are the route."""
    state('load', 3); route = []; k = 0; at = []
    for t in range(2, END + 2, 2):
        x, _, z = place()
        if math.hypot(points[k][0] - x, points[k][1] - z) < 600: k = (k + 1) % len(points)
        off = turned(math.atan2(points[k][0] - x, points[k][1] - z) * 32768 / math.pi, heading())
        keys = 'UP' if abs(off) < 2000 else 'UP+RIGHT' if off * sign > 0 else 'UP+LEFT'
        put(1, keys); ask('step', frames=2, wait=True)
        if route and route[-1][0] == keys: route[-1][1] += 2
        else: route.append([keys, 2])
        if t > SKIP and t % 30 == 0: at.append((place(), health()))
    put(1)
    return route, at

def search():
    """Loops of points on the first ground, along its mossy walls: each is driven, then its recorded buttons are played again for a sheet, a
    picture every half second. The same places must come out, or the route is not the game's own."""
    state('load', 3); h = heading(); put(1, 'RIGHT'); step(20); put(1); sign = 1 if turned(heading(), h) > 0 else -1
    say('RIGHT turns the heading by', turned(heading(), h))
    loops = {'a': [(26400, 28100), (25600, 28700), (26600, 29300), (28200, 28900), (28600, 28200), (27200, 28000)],
             'b': [(27000, 28000), (25500, 28100), (25900, 29100), (28000, 29000), (28800, 28200)],
             'c': [(26000, 29000), (25500, 28100), (27000, 28100), (28500, 29000), (28800, 28200), (27200, 28400)],
             'd': [(25500, 28100), (28700, 28100)],
             'e': [(25600, 28400), (25500, 29400), (27400, 29300), (28700, 28500), (27000, 27950)],
             'f': [(26500, 28000), (28800, 28000), (28500, 29200), (26800, 28800), (25300, 28000)]}
    routes = {}
    for name, points in loops.items():
        route, at = drive(points, sign); routes[name] = route
        state('load', 3); files = []; again = []
        for t in steps(route):
            if t > SKIP and t % 30 == 0:
                png = f'{OUT_}/{name}-{t:04d}.png'; ask('screenshot_hires', path=png); files.append((png, png[:-4] + '.jpg')); again.append((place(), health()))
        convert(files); sheet([j for _, j in files], f'{OUT_}/loop-{name}.png', 6)
        for _, j in files: os.remove(j)
        moves = [math.dist(a[0], b[0]) for a, b in zip(at, at[1:])]
        print(f'loop {name}: {sum(m < 300 for m in moves)} of {len(moves)} half seconds nearly standing, mean {sum(moves) / len(moves):.0f}, '
              f'alive {all(v > 0 for _, v in at)}, replay {"the same" if at == again else "DIFFERS"}')
    json.dump(routes, open(f'{OUT_}/candidates.json', 'w'))

def textures(hd):
    ask('hd_textures', replacements=int(hd)); ask('dithering', mode=0 if hd else 1)
def applied(): return call('hd_textures').get('applied_draws', 0)

to_menu(); frames(20); press('LEFT', after=90); press('CROSS', after=240); press('RIGHT', after=90)
info = call('hd_textures')
if not info.get('active'): fail(f'no HD pack: {info}')
r = call('pause')
if not r.get('ok'): fail(f'no pause (PSX_X_DEBUG_PAUSE=1 is missing): {r}')
os.makedirs(D, exist_ok=True); state('save')
if WHAT == 'search':
    textures(False); to_level(); state('save', 3); search(); print('ROUTE OK'); sys.exit(0)
route = [(k, int(n)) for k, n in json.load(open(WHAT))]
json.dump(route, open(f'{D}/route.json', 'w'))
lines = []; places = {}
for folder, hd in (('hd', True), ('original', False)):
    shutil.rmtree(f'{D}/{folder}', ignore_errors=True); os.makedirs(f'{D}/{folder}')
    textures(hd); to_level(); before = applied(); pairs = []; at = []
    state('save', 3 if hd else 4)             # both passes, as in the search; slot 3 is also for the cut scene
    for t in steps(route):
        if SKIP < t <= END:
            png = f'{D}/{folder}/f{len(pairs):04d}.png'; ask('screenshot_hires', path=png); pairs.append((png, png[:-4] + '.jpg'))
            if len(pairs) % 15 == 0: at.append((place(), health()))
    if hd:                                       # the same HD view with the console's dithering and without, to judge it
        for mode in (1, 0):
            ask('dithering', mode=mode); step(4); ask('screenshot_hires', path=f'{OUT_}/dither-{mode}.png')
        step(4)
    convert(pairs); places[folder] = at
    drawn = applied() - before
    lines.append(f'{folder}: {len(pairs)} pictures, HD textures {"on, dithering off" if hd else "off, dithering on"}, {drawn} draws replaced')
    if bool(drawn) != hd: fail(f'the HD textures are not as asked: {lines[-1]}')
    say(lines[-1])
    sheet([f'{D}/{folder}/f{i:04d}.jpg' for i in range(0, PICTURES, 15)], f'{OUT_}/{folder}.png')
    sheet([f'{D}/{folder}/f{i:04d}.jpg' for i in range(200, 210)], f'{OUT_}/{folder}-row.png')
if places['hd'] != places['original']: fail('the two takes did not play the same way')
if any(h <= 0 for _, h in places['hd']): fail('Lara died in the take')
slow = min(math.dist(a[0], b[0]) for a, b in zip(places['hd'], places['hd'][1:]))
lines.append(f'Lara alive all along; least ground covered in half a second: {slow:.0f} (a room square is 1024)')
# the cut scene: the console's level skip, then what follows the Jungle
shutil.rmtree(f'{D}/cut', ignore_errors=True); os.makedirs(f'{D}/cut')
textures(True); state('load', 3); ask('continue'); before = applied()
for k in 'L2 R2 L2 L2 R2 L2 R2 L2 R2 L2 L2 L2 L2 R2 L2 R2 R2 R2 R2 L2'.split(): press(k, hold=4, after=4)
pairs = []
for n in range(32):
    frames(45); png = f'{D}/cut/c{n:02d}.png'; ask('screenshot_hires', path=png); pairs.append((png, png[:-4] + '.jpg'))
    if n == 26: press('CROSS', after=30)
convert(pairs); sheet([j for _, j in pairs], f'{OUT_}/cut.png', 4)
lines.append(f'cut scene: {applied() - before} draws replaced')
miss = call('dispatch_stats').get('miss_total')
open(f'{D}/take.txt', 'w').write(f'''Tomb Raider III (USA, SLUS-00691), the Jungle, public kit 0.2.0
route (buttons, VBlanks), played from one save state: {json.dumps(route)}
pictures: one every second VBlank (30 a second), the first {SKIP} VBlanks after the load left out; drawn at 4x, shown 4:3 at 1920x1440, cut to 1920x1080
''' + '\n'.join(lines) + f'''
cut/: the cut scene after the Jungle (HD, dithering off), reached by the level skip, one picture every 45 VBlanks
played by a script, buttons only; unknown dispatches: {miss}
''')
print(open(f'{D}/take.txt').read()); shutil.copy(f'{D}/take.txt', OUT_)
if miss != 0: fail('code was called that nobody translated')
print('ROUTE OK')
