# Build all VEXOR sprite frames, the five bosses and the trader portrait from the
# Higgsfield images in src/ -> sprites.json + previews (build/art_*.png)
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from c64conv import load_classes, to_fat, place, preview

SRC = os.path.join(HERE, 'src') + '/'
def blank(w=12, h=21): return [[0] * w for _ in range(h)]
def conv(name, body, box, flip=False, valign='center', halign='center', cover=0.42, w=12, h=21):
    cls = load_classes(SRC + name + '.png', body)
    arr = to_fat(cls, box, cover=cover, flip=flip)
    return place(blank(w, h), arr, box, valign, halign)
def copy(p): return [r[:] for r in p]
def rows_used(p):
    ys = [y for y, r in enumerate(p) if any(r)]
    return min(ys), max(ys)
def vflip(p): return [r[:] for r in p[::-1]]
def hflip(p): return [r[::-1] for r in p]
def recolour(p, frm, to, cond=lambda x, y: True):
    q = copy(p)
    for y in range(len(q)):
        for x in range(len(q[0])):
            if q[y][x] == frm and cond(x, y): q[y][x] = to
    return q

# body colours the images were asked for
VIOLET, GREEN, SALMON, GREY, BROWN, LGREY, PURPLE, RED, ORANGE, YELLOW = (
    (0x78, 0x69, 0xC4), (0x55, 0xA0, 0x49), (0xB8, 0x69, 0x62), (0x8A, 0x8A, 0x8A), (0x8B, 0x54, 0x29),
    (0xA8, 0xA8, 0xA8), (0x8B, 0x3F, 0x96), (0xA0, 0x3A, 0x3A), (0xC0, 0x70, 0x30), (0xD8, 0xD8, 0x60))
A = {}

# ship (nose up): 0 normal, 1 engine flame, 2/3 banking (lower half shifted)
s = conv('ship', VIOLET, (0, 1, 12, 17), valign='top')
_, yb = rows_used(s)
fl = copy(s)
for x in range(12):
    if s[yb][x]: fl[yb + 1][x] = 3
    if s[yb][x] and yb + 2 < 21 and 4 <= x <= 7: fl[yb + 2][x] = 2
def bank(p, d):
    q = blank()
    for y in range(21):
        for x in range(12):
            if p[y][x]:
                nx = x + (d if y > 8 else 0)
                if 0 <= nx < 12: q[y][nx] = p[y][x]
    return q
A['ship'] = [s, fl, bank(s, -1), bank(s, 1)]

# flyer (bug): wings flap, the outer columns move up and down
f0 = conv('flyer', GREEN, (0, 2, 12, 17))
fr = []
for d in [0, 1, 2, 1]:
    q = blank()
    for y in range(21):
        for x in range(12):
            if f0[y][x]:
                ny = y - d if (x <= 2 or x >= 9) else y
                if 0 <= ny < 21: q[ny][x] = f0[y][x]
    fr.append(q)
A['flyer'] = fr

# swoop (points down): exhaust at the top flickers; riser = the same ship pointing up
sw = conv('swoop', SALMON, (0, 4, 12, 13))
y0, _ = rows_used(sw)
sw2 = copy(sw)
for x in range(12):
    if sw2[y0][x]: sw2[y0][x] = 3
A['swoop'] = [sw, sw2]
A['riser'] = [vflip(sw), vflip(sw2)]

# turret: muzzle flash at the end of the barrel
t = conv('turret', GREY, (0, 0, 12, 21))
_, yb = rows_used(t)
t2 = copy(t)
for y in (yb - 1, yb):
    for x in range(12):
        if t2[y][x]: t2[y][x] = 3
A['turret'] = [t, t2]

r = conv('rock', BROWN, (0, 1, 12, 19))
A['rock'] = [r, vflip(hflip(r))]

# diver: the tip of the spike blinks
dv = conv('diver', LGREY, (1, 0, 10, 21))
_, yb = rows_used(dv)
dv2 = recolour(dv, 2, 3, lambda x, y: y >= yb - 3)
dv2 = recolour(dv2, 1, 3, lambda x, y: y >= yb - 1)
A['diver'] = [dv, dv2]

# sider: the lights of the disc run along
sd = conv('sider', PURPLE, (0, 4, 12, 13))
lit = [(x, y) for y in range(21) for x in range(12) if sd[y][x] == 3 and y > 10]
sd2 = copy(sd)
for x, y in lit:
    if x % 2: sd2[y][x] = 1
sd1 = copy(sd)
for x, y in lit:
    if x % 2 == 0: sd1[y][x] = 1
A['sider'] = [sd1, sd2]

# mine: spikes turn (mirror), light blinks
mi = conv('mine', RED, (0, 0, 12, 21), cover=0.36)
A['mine'] = [mi, recolour(hflip(mi), 3, 2)]

# pod: the core pulses
po = conv('pod', ORANGE, (0, 0, 12, 21))
A['pod'] = [po, recolour(po, 3, 2, lambda x, y: 3 <= x <= 8 and 7 <= y <= 13)]

# credit bubbles: small and big (with the credit sign of the shop)
A['bubble'] = [conv('bubble', YELLOW, (3, 5, 6, 11)), conv('bubble', YELLOW, (1, 2, 10, 17))]

# capsules E (energy) and S (speed): generated capsule + letter in its window
cap = conv('capsule', SALMON, (1, 1, 10, 19))
LET = {'E': ["333.", "3...", "33..", "3...", "333."], 'S': [".33.", "3...", ".33.", "...3", "333."]}
caps = []
for l in "ES":
    q = copy(cap)
    for y in range(7, 14):
        for x in range(3, 9): q[y][x] = 1
    for yy, row in enumerate(LET[l]):
        for xx, c in enumerate(row):
            if c == '3': q[8 + yy][4 + xx] = 3
    caps.append(q)
A['capsule'] = caps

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

# enemy bullet: pulses between two sizes
A['ebullet'] = [conv('ebullet', SALMON, (4, 7, 4, 7)), conv('ebullet', SALMON, (3, 6, 6, 9))]

# trader portrait, 36 x 42 (3 x 2 sprites)
A['trader'] = conv('trader', GREEN, (0, 0, 36, 42), w=36, h=42, cover=0.40)

# bosses (36 x 63) and their flash frames (highlights dim)
BOSSES = [('boss1', BROWN), ('boss2', PURPLE), ('boss3', GREY), ('boss4', RED), ('boss5', GREEN)]
for i, (src, rgb) in enumerate(BOSSES):
    b = conv(src, rgb, (0, 0, 36, 63), w=36, h=63, cover=0.40)
    A['boss%d' % (i + 1)] = b
    A['bossalt%d' % (i + 1)] = recolour(b, 3, 2)

BIG = ('boss', 'trader')
json.dump({k: ([[''.join(map(str, r)) for r in f] for f in v] if not k.startswith(BIG)
               else [''.join(map(str, r)) for r in v]) for k, v in A.items()},
          open(os.path.join(HERE, 'sprites.json'), 'w'))

# previews in game colours (into build/)
OUT = os.path.join(HERE, '..', '..', 'build'); os.makedirs(OUT, exist_ok=True)
GC = dict(ship=14, flyer=5, swoop=10, riser=13, turret=12, rock=9, diver=15, sider=4, mine=2, pod=8,
          bubble=7, capsule=10, explode=7, ebullet=10)
items = [(f, GC[k]) for k in GC for f in A[k]]
preview(items, os.path.join(OUT, 'art_sprites.png'), cols=10, scale=4)
preview([(A['boss%d' % (i + 1)], c) for i, c in enumerate([9, 4, 12, 2, 5])] + [(A['trader'], 5)],
        os.path.join(OUT, 'art_bosses.png'), cols=6, scale=3)
print('ok', {k: len(v) for k, v in A.items() if not k.startswith(BIG)})
