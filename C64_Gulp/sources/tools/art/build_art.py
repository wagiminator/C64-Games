# Build all GULP! fish, predators, the jellyfish and the three bosses from the Higgsfield
# images in src/ -> sprites.json + previews (build/art_*.png). All images face right; the
# game mirrors them for the other direction. Target boxes follow the original sprites, so
# the collision boxes in fish.asm still fit.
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
def bbox(p):
    ys = [y for y in range(len(p)) if any(p[y])]
    xs = [x for x in range(len(p[0])) if any(r[x] for r in p)]
    return min(xs), min(ys), max(xs), max(ys)

def flap(p, part=0.32, d=-1):
    # tail beat: the rear part of the fish (left side) moves one row
    x0, y0, x1, y1 = bbox(p)
    cut = x0 + int((x1 - x0 + 1) * part)
    q = copy(p)
    for y in range(len(p)):
        for x in range(x0, cut + 1): q[y][x] = 0
    for y in range(len(p)):
        for x in range(x0, cut + 1):
            ny = y + d
            if p[y][x] and 0 <= ny < len(p): q[ny][x] = p[y][x]
    return q

def mouth(p, size):
    # open mouth: a wedge cut into the front, edged with outline
    x0, y0, x1, y1 = bbox(p)
    cy = (y0 + y1) // 2 + 1
    xf = max(x for x in range(len(p[0])) if p[cy][x])
    q = copy(p)
    cut = set()
    for k in range(size + 1):
        for yy in range(-(k // 2), k // 2 + 1):
            x, y = xf - size + k, cy + yy
            if 0 <= x < len(p[0]): q[y][x] = 0; cut.add((x, y))
    for (x, y) in cut:
        for dx, dy in ((-1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in cut and 0 <= x + dx < len(p[0]) and q[y + dy][x + dx] in (2, 3):
                q[y + dy][x + dx] = 1
    return q

def sway(p, y_from):
    # tentacles: bands of rows below y_from move sideways
    q = copy(p)
    for y in range(y_from, len(p)):
        d = [0, 1, 1, 0, -1, -1][((y - y_from) // 3) % 6]
        row = [0] * len(p[0])
        for x in range(len(p[0])):
            if p[y][x]:
                nx = min(len(p[0]) - 1, max(0, x + d)); row[nx] = p[y][x]
        q[y] = row
    return q

# body colours the images were asked for
ORANGE, LGREEN, PURPLE, SALMON, LGREY, CYAN, RED, GREEN, GREY, STEEL, PINK, LBLUE = (
    (0xC0, 0x70, 0x30), (0x94, 0xE0, 0x89), (0x8B, 0x3F, 0x96), (0xB8, 0x69, 0x62), (0xA8, 0xA8, 0xA8),
    (0x6A, 0xBF, 0xC6), (0xA0, 0x3A, 0x3A), (0x55, 0xA0, 0x49), (0x8A, 0x8A, 0x8A), (0x7A, 0x8F, 0xA6),
    (0xE0, 0xA0, 0xC0), (0x7C, 0x70, 0xDA))
A = {}

# Size ladder: the game lets the player of size p eat fish of tier t <= p + 1 (fish.asm,
# ktier - 1 <= psize). To make this obvious, every fish and player size gets a target
# area (number of pixels) that grows in steps of about 1.35:
#   tier 1 < player 0 < tier 2 < player 1 < tier 3 < player 2
LADDER = dict(T1=28, P0=44, T2=62, P1=86, T3=115, P2=150)
def area(p): return sum(1 for r in p for v in r if v)
def fit(name, rgb, target, cover=0.42):
    # try every height, keep the conversion whose area is closest to the target
    best = None
    for h in range(4, 20):
        box = (0, 10 - h // 2, 12, h)
        f = conv(name, rgb, box, cover=cover)
        d = abs(area(f) - target)
        if best is None or d < best[0]: best = (d, f)
    return best[1]

# player: 3 sizes x (swim, tail beat, mouth open)
P = []
for size in range(3):
    p = fit('player', ORANGE, LADDER['P%d' % size])
    P += [p, flap(p), mouth(p, [1, 2, 3][size])]
A['player'] = P

# edible species, zone by zone (tier 1, 2, 3): (swim, tail beat)
FISH = [('minnow', LGREEN), ('stripy', PURPLE), ('puffer', SALMON),
        ('sardine', LGREY), ('angel', CYAN), ('snapper', RED),
        ('glowfish', GREEN), ('hatchet', LGREY), ('viper', PURPLE)]
for i, (name, rgb) in enumerate(FISH):
    f = fit(name, rgb, LADDER['T%d' % (i % 3 + 1)], cover=0.34 if name in ('hatchet', 'viper') else 0.42)
    A[name] = [f, flap(f, 0.25)]

# collision boxes in sprite pixels (x 0-23, y 0-20, end exclusive), symmetric to the
# middle since the sprites are mirrored. The tables in fish.asm hold one box per tier for
# all three zones, so the boxes of the three species are averaged.
def pbox(f):
    x0, y0, x1, y1 = bbox(f)
    half = max(12 - x0 * 2, (x1 + 1) * 2 - 12)
    return half, y0, y1 + 1
def avg(boxes): return [round(sum(b[i] for b in boxes) / len(boxes)) for i in range(3)]
BOX = {}
for t in range(3):
    h, y0, y1 = avg([pbox(A[FISH[z * 3 + t][0]][0]) for z in range(3)])
    BOX['eat T%d' % (t + 1)] = (12 - h + 1, 12 + h - 1, y0, y1)
    BOX['die T%d' % (t + 1)] = (12 - h + 3, 12 + h - 3, y0 + 1, y1 - 1)
for size in range(3):
    h, y0, y1 = pbox(A['player'][size * 3])
    BOX['player %d' % size] = (12 - h + 2, 12 + h - 2, y0 + 1, y1 - 1)

# predators: 24 x 21 (two sprites)
for name, rgb, box in [('barracuda', GREY, (0, 6, 24, 9)), ('shark', STEEL, (0, 3, 24, 15)), ('gulper', GREY, (0, 3, 24, 15))]:
    f = conv(name, rgb, box, w=24, h=21)
    A[name] = [f, flap(f, 0.2)]

# jellyfish: the bell pulses
A['jelly'] = [conv('jelly', PINK, (1, 2, 10, 15), cover=0.34), conv('jelly', PINK, (0, 3, 12, 14), cover=0.34)]

# bosses: 24 x 42 (2 x 2 sprites)
g = conv('boss1', GREEN, (0, 4, 24, 34), w=24, h=42, cover=0.40)
o = conv('boss2', SALMON, (0, 1, 24, 41), w=24, h=42, cover=0.40)
a = conv('boss3', LBLUE, (0, 4, 24, 34), w=24, h=42, cover=0.40)
A['grouper'] = [g, flap(g, 0.2)]
A['octopus'] = [o, sway(o, 20)]
A['angler'] = [a, flap(a, 0.2)]

json.dump({k: [[''.join(map(str, r)) for r in f] for f in v] for k, v in A.items()},
          open(os.path.join(HERE, 'sprites.json'), 'w'))

OUT = os.path.join(HERE, '..', '..', 'build'); os.makedirs(OUT, exist_ok=True)
GC = dict(player=8, minnow=13, stripy=4, puffer=10, sardine=15, angel=3, snapper=2, glowfish=5, hatchet=15,
          viper=4, jelly=1)
preview([(f, GC[k]) for k in GC for f in A[k]], os.path.join(OUT, 'art_fish.png'), cols=11, scale=4)
preview([(f, c) for k, c in (('barracuda', 12), ('shark', 11), ('gulper', 12)) for f in A[k]],
        os.path.join(OUT, 'art_pred.png'), cols=2, scale=4)
preview([(f, c) for k, c in (('grouper', 5), ('octopus', 10), ('angler', 14)) for f in A[k]],
        os.path.join(OUT, 'art_bosses.png'), cols=6, scale=3)
print('ok', {k: len(v) for k, v in A.items()})
print('areas', {k: area(A[k][0]) for k in A if k in dict(FISH) or k == 'player'},
      [area(A['player'][i * 3]) for i in range(3)])
print('boxes (x0, x1, y0, y1) for fish.asm and player.asm:', BOX)
