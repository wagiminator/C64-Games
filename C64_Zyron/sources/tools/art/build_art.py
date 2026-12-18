# Build all ZYRON sprite frames and the six bosses from the Higgsfield images -> sprites.json + previews
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from c64conv import load_classes, to_fat, place, preview, PAL

SRC = os.path.join(HERE, 'src') + '/'
def rgb(i): return PAL[i]
def blank(w=12, h=21): return [[0] * w for _ in range(h)]
def conv(name, body, box, flip=False, valign='center', halign='center', cover=0.42, w=12, h=21):
    cls = load_classes(SRC + name + '.png', body)
    arr = to_fat(cls, box, cover=cover, flip=flip)
    return place(blank(w, h), arr, box, valign, halign)
def copy(p): return [r[:] for r in p]
def cols_used(p):
    xs = [x for r in p for x, v in enumerate(r) if v]
    return min(xs), max(xs)

# prompt body colours (what the images were asked for)
VIOLET, ORANGE, GREEN, LRED, GREY, BROWN, YELLOW, RED, PURPLE = (
    (0x78, 0x69, 0xC4), (0xB8, 0x6A, 0x2A), (0x55, 0xA0, 0x49), (0xB8, 0x69, 0x62), (0x78, 0x78, 0x78),
    (0x8B, 0x54, 0x29), (0xBF, 0xCE, 0x72), (0x88, 0x39, 0x3A), (0x8B, 0x3F, 0x96))
A = {}

# ship: 0 level, 1 up, 2 down, 3 flame flicker
s = conv('ship', VIOLET, (0, 4, 12, 11))
def tilt(p, d):
    q = blank()
    for y in range(21):
        for x in range(12):
            if p[y][x]:
                ny = y + (d if x >= 6 else 0)
                if 0 <= ny < 21: q[ny][x] = p[y][x]
    return q
x0, _ = cols_used(s)
fl = copy(s)
for y in range(21):
    if fl[y][x0]: fl[y][x0] = 3
A['ship'] = [s, tilt(s, -1), tilt(s, 1), fl]

# orb: core pulses (white centre pixels come and go)
o = conv('orb_b', ORANGE, (1, 1, 11, 19))
wp = [(x, y) for y in range(21) for x in range(12) if o[y][x] == 3]
cxw = sum(x for x, y in wp) / len(wp); cyw = sum(y for x, y in wp) / len(wp)
rmax = max(((x - cxw) * 2) ** 2 + (y - cyw) ** 2 for x, y in wp) ** 0.5
fr = []
for f in range(4):                                  # the core pulses: 100 / 80 / 60 / 80 %
    q = copy(o)
    r = rmax * [1.0, 0.8, 0.6, 0.8][f] + 0.01
    for x, y in wp:
        if (((x - cxw) * 2) ** 2 + (y - cyw) ** 2) ** 0.5 > r: q[y][x] = 2
    fr.append(q)
A['orb'] = fr

A['missile'] = [conv('missile', LRED, (1, 8, 10, 5), flip=True)]

ch = conv('charge', YELLOW, (0, 0, 24, 21), w=24, cover=0.35)
A['charge'] = [[r[:12] for r in ch], [r[12:] for r in ch]]

eb = conv('ebullet', LRED, (3, 6, 6, 9))
eb2 = copy(eb)
for y in range(21):
    for x in range(12):
        if eb2[y][x] == 2 and (x + y) % 2: eb2[y][x] = 3
A['ebullet'] = [eb, eb2]

d = conv('drone', GREEN, (0, 5, 12, 11))
fr = []
for f in range(4):
    q = copy(d)
    for y in range(11, 21):
        for x in range(12):
            if q[y][x] == 3 and (x // 2 + f) % 4 >= 2: q[y][x] = 2
    fr.append(q)
A['drone'] = fr

da = conv('dart', LRED, (0, 6, 12, 9))
_, x1 = cols_used(da)
da2 = copy(da)
for y in range(21):
    if da2[y][x1]: da2[y][x1] = 3
A['dart'] = [da, da2]

A['turret'] = [conv('turret0', GREY, (1, 7, 10, 14), valign='bottom'),
               conv('turret1', GREY, (1, 7, 10, 14), valign='bottom')]
A['turretc'] = [p[::-1] for p in A['turret']]

r = conv('rock', BROWN, (0, 0, 12, 21))
A['rock'] = [r, [row[::-1] for row in r[::-1]]]

c = conv('carrier', PURPLE, (0, 4, 12, 13))
c2 = copy(c)
for y in range(21):
    for x in range(12):
        if c2[y][x] == 3 and x % 3 == 0: c2[y][x] = 2
A['carrier'] = [c, c2]

# explosion: growing burst, white -> yellow -> grey
cls = load_classes(SRC + 'explode.png', YELLOW)
ex = []
for f, (w, h) in enumerate([(4, 6), (6, 9), (8, 12), (10, 16), (12, 19), (12, 21)]):
    box = ((12 - w) // 2, (21 - h) // 2, w, h)
    q = place(blank(), to_fat(cls, box, cover=0.30 + 0.05 * f), box)
    for y in range(21):
        for x in range(12):
            v = q[y][x]
            if f == 0 and v: q[y][x] = 3
            elif f >= 4 and v == 3: q[y][x] = 2
            if f == 5 and v == 2 and (x + y) % 2: q[y][x] = 1
    ex.append(q)
A['explode'] = ex

# power-up capsules: generated capsule + the letters of the game
cap = conv('capsule', RED, (0, 2, 12, 17))
LET = {
    'L': ["3...", "3...", "3...", "3...", "333."], 'S': [".33.", "3...", ".33.", "...3", "333."],
    'H': ["3..3", "3..3", "3333", "3..3", "3..3"], 'O': [".33.", "3..3", "3..3", "3..3", ".33."],
    '+': ["....", ".3..", "333.", ".3..", "...."], 'B': ["333.", "3..3", "333.", "3..3", "333."]}
pu = []
for l in "LSHO+B":
    q = copy(cap)
    for y in range(7, 14):
        for x in range(3, 9):
            q[y][x] = 1 if q[y][x] else 0           # calm window behind the letter
    for yy, row in enumerate(LET[l]):
        for xx, ch_ in enumerate(row):
            if ch_ == '3': q[8 + yy][4 + xx] = 3
    pu.append(q)
A['powerup'] = pu

# hopper: legs move
hp = conv('hopper', (0x94, 0xE0, 0x89), (0, 4, 12, 16), valign='bottom')
hp2 = copy(hp)
ys = [y for y in range(21) if any(hp[y])]
for y in ys[-2:]:
    hp2[y] = [0] + hp[y][:-1] if y == ys[-1] else hp[y][1:] + [0]
A['hopper'] = [hp, hp2]
# mine: spikes turn (mirror), light blinks
mi = conv('mine', RED, (0, 0, 12, 21))
mi2 = [row[::-1] for row in mi]
for y in range(21):
    for x in range(12):
        if mi2[y][x] == 3: mi2[y][x] = 2
A['mine'] = [mi, mi2]
# chaser: points right, exhaust flickers at the left end
chs = conv('chaser', (0x9F, 0x9F, 0x9F), (0, 5, 12, 11))
x0, _ = cols_used(chs)
chs2 = copy(chs)
for y in range(21):
    if chs2[y][x0]: chs2[y][x0] = 3
A['chaser'] = [chs, chs2]

# bosses (36 x 63) and their flash frames (highlights dim)
BOSSES = [('boss_c', ORANGE), ('oculus_b', (0x8B, 0x3F, 0x96)), ('cryo_a', (0x67, 0xB6, 0xBD)),
          ('magma_a', RED), ('dread_b', GREY), ('hive_b', GREEN)]
for i, (src, rgb) in enumerate(BOSSES):
    b = conv(src, rgb, (0, 0, 36, 63), w=36, h=63, cover=0.40)
    alt = copy(b)
    for y in range(63):
        for x in range(36):
            if alt[y][x] == 3: alt[y][x] = 2
    A['boss%d' % (i + 1)] = b
    A['bossalt%d' % (i + 1)] = alt

json.dump({k: ([[''.join(map(str, r)) for r in f] for f in v] if not k.startswith('boss')
               else [''.join(map(str, r)) for r in v]) for k, v in A.items()},
          open(os.path.join(HERE, 'sprites.json'), 'w'))

# previews in game colours (into build/)
OUT = os.path.join(HERE, '..', '..', 'build'); os.makedirs(OUT, exist_ok=True)
GC = dict(ship=14, orb=8, missile=10, charge=7, ebullet=10, drone=5, dart=10, turret=12, turretc=12,
          rock=9, carrier=4, explode=7, powerup=2)
items = []
GC.update(hopper=13, mine=2, chaser=15)
for k in ['ship', 'orb', 'drone', 'dart', 'turret', 'turretc', 'rock', 'carrier', 'hopper', 'mine', 'chaser', 'ebullet', 'missile', 'explode', 'powerup']:
    for i, f in enumerate(A[k]):
        items.append((f, [2, 8, 7, 1, 7, 8][i] if k == 'powerup' else GC[k]))
preview(items, os.path.join(OUT, 'art_sprites.png'), cols=10, scale=4)
preview([(ch, 7)], os.path.join(OUT, 'art_charge.png'), cols=1, scale=4)
preview([(A['boss%d' % (i + 1)], c) for i, c in enumerate([8, 4, 3, 2, 12, 5])], os.path.join(OUT, 'art_bosses.png'), cols=3, scale=3)
print('ok', {k: len(v) for k, v in A.items() if not k.startswith('boss')})
