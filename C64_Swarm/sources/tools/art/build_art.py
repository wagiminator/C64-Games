# Build the SWARM sprites (cannon, mystery ship, capsules, explosions) and the three
# motherships from the Higgsfield images in src/ -> sprites.json + previews (build/art_*.png)
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from c64conv import load_classes, to_fat, place, preview

SRC = os.path.join(HERE, 'src') + '/'
def blank(w=12, h=21): return [[0] * w for _ in range(h)]
def conv(name, body, box, valign='center', halign='center', cover=0.42, w=12, h=21):
    arr = to_fat(load_classes(SRC + name + '.png', body), box, cover=cover)
    return place(blank(w, h), arr, box, valign, halign)
def copy(p): return [r[:] for r in p]

# body colours the images were asked for
LGREEN, SALMON, GREY, YELLOW, PURPLE, LBLUE = (
    (0x94, 0xE0, 0x89), (0xB8, 0x69, 0x62), (0x8A, 0x8A, 0x8A), (0xD8, 0xD8, 0x60),
    (0x8B, 0x3F, 0x96), (0x7C, 0x70, 0xDA))
A = {}

# laser cannon: the lowest 8 rows of the sprite
import numpy as np
pc = np.repeat(load_classes(SRC + 'player.png', LGREEN), 2, axis=1)       # the image is drawn too narrow
A['player'] = [place(blank(), to_fat(pc, (0, 13, 12, 8), cover=0.42), (0, 13, 12, 8), 'bottom')]

# mystery ship: the lights of the disc run along
u = conv('ufo', SALMON, (0, 3, 12, 12))
lit = [(x, y) for y in range(21) for x in range(12) if u[y][x] == 3 and y > 8]
u1, u2 = copy(u), copy(u)
for x, y in lit:
    if x % 2: u1[y][x] = 1
    else: u2[y][x] = 1
A['ufo'] = [u1, u2]

# capsules R, D, S, +: generated capsule + letter in its window (colour per capsule)
cap = conv('capsule', GREY, (1, 1, 10, 19))
LET = {'R': ["333.", "3..3", "333.", "3.3.", "3..3"], 'D': ["333.", "3..3", "3..3", "3..3", "333."],
       'S': [".33.", "3...", ".33.", "...3", "333."], '+': ["....", ".3..", "333.", ".3..", "...."]}
caps = []
for l in "RDS+":
    q = copy(cap)
    for y in range(7, 14):
        for x in range(3, 9): q[y][x] = 1
    for yy, row in enumerate(LET[l]):
        for xx, c in enumerate(row):
            if c == '3': q[8 + yy][4 + xx] = 3
    caps.append(q)
A['capsule'] = caps

# explosions: growing burst, white -> yellow -> grey; the alien one in the middle of
# the sprite, the cannon's one at the bottom
cls = load_classes(SRC + 'explode.png', YELLOW)
def burst(sizes, bottom):
    out = []
    for f, (w, h) in enumerate(sizes):
        y0 = 21 - h if bottom else (21 - h) // 2
        box = ((12 - w) // 2, y0, w, h)
        q = place(blank(), to_fat(cls, box, cover=0.30 + 0.06 * f), box)
        for y in range(21):
            for x in range(12):
                v = q[y][x]
                if f == 0 and v: q[y][x] = 3
                elif f >= 2 and v == 3: q[y][x] = 2
                if f == 3 and v == 2 and (x + y) % 2: q[y][x] = 1
        out.append(q)
    return out
A['aexpl'] = burst([(5, 7), (7, 11), (10, 15), (12, 19)], False)
A['pdie'] = burst([(6, 6), (8, 9), (10, 12), (12, 14)], True)

# motherships: 24 x 21 multicolour canvas (two sprites, expanded in X and Y)
for i, (src, rgb) in enumerate([('boss1', PURPLE), ('boss2', SALMON), ('boss3', LBLUE)]):
    A['boss%d' % (i + 1)] = conv(src, rgb, (0, 0, 24, 21), w=24, h=21, cover=0.40)

json.dump({k: ([[''.join(map(str, r)) for r in f] for f in v] if not k.startswith('boss')
               else [''.join(map(str, r)) for r in v]) for k, v in A.items()},
          open(os.path.join(HERE, 'sprites.json'), 'w'))

OUT = os.path.join(HERE, '..', '..', 'build'); os.makedirs(OUT, exist_ok=True)
GC = dict(player=13, ufo=10, capsule=10, aexpl=7, pdie=7)
items = [(f, [10, 14, 5, 7][i] if k == 'capsule' else GC[k]) for k in GC for i, f in enumerate(A[k])]
preview(items, os.path.join(OUT, 'art_sprites.png'), cols=8, scale=4)
preview([(A['boss%d' % (i + 1)], c) for i, c in enumerate([4, 10, 14])], os.path.join(OUT, 'art_bosses.png'), cols=3, scale=4)
print('ok', {k: len(v) for k, v in A.items() if not k.startswith('boss')})
