# 1 CORAL SKY: sunset islands / glowing night
from lvl import *
def build():
    L = Level(1, 'CORAL SKY'); base(L); rnd = random.Random(11)
    TL, TS = (9, 8, 7), (6, 14, 3); L.d22, L.d23 = (9, 6), (8, 14)
    L.mr = (2, 18); L.par = (.5, .25); L.ymin, L.ymax = 52, 206
    L.sky = ([6, 6, 6, 4, 4, 4, 4, 10, 10, 10, 10, 10, 7, 7, 7, 7, 7, 7, 7, 14, 14, 6, 6, 6, 6], [0]*9+[6]*10+[0]*6)
    # hires layers: far rows 14, middle 15-17
    x = np.arange(64); far = np.zeros((8, 64), bool); h1 = 4.2-3*noise(64, 3)
    for i in x: far[int(max(0, h1[i])):, i] = 1
    mid = np.zeros((24, 64), bool); h2 = 10-8*noise(64, 8, ((1, 1), (2, .8), (5, .3)))
    for i in x: mid[int(max(0, h2[i])):, i] = 1
    mid2 = mid.copy()
    for k in range(26):
        i, y = rnd.randrange(64), rnd.randrange(24)
        if mid2[y, i]: mid2[y, i] = 0
    mid1 = mid.copy()
    for y in range(24):
        for i in x:
            if y > h2[i]+3 and (i+y) % 4 == 0 and y % 2 == 0: mid1[y, i] = 0
    layers(L, (far, far), (mid1, mid2))
    for r, k in ((14, 0), (15, 1), (16, 2), (17, 3)): L.bgb[r] = 0x80 | k*8
    L.rowc = ([8|7]*14+[4]+[2]*3+[8|7]+[1]*6, [8|3]*14+[4]+[0]*3+[8|3]+[1]*6)
    for r in (15, 16, 17): L.rowc[1][r] = 0
    # strips: clouds, sea, reef
    W = 32; a = np.zeros((16, W*4), int); b = np.zeros((16, W*4), int)
    yy, xx = np.mgrid[0:16, 0:W*4]
    for k in range(9):
        cx, cy, r = rnd.randrange(W*4), 4+rnd.random()*7, 3+rnd.random()*5
        for o in (-W*4, 0, W*4):
            d = ((xx-cx-o)*2/(r*2.3))**2+((yy-cy)/r*1.5)**2; m = d < 1; a[m & (yy > cy)] = 1; a[m & (yy <= cy)] = 2; e = m & (yy <= cy-r*.36); a[e] = 3
    for k in range(12): b[rnd.randrange(16), rnd.randrange(W*4)] = rnd.choice((1, 2, 3))
    a[0] = a[15] = 0; b[0] = b[15] = 0
    n = strip(L, (0, 1), .25, a, b, (4, 6), (10, 14), maxn=22)
    a = np.zeros((16, W*4), int); b = a.copy(); w1 = 3+2*np.sin(np.arange(W*4)*2*np.pi/32)+np.sin(np.arange(W*4)*2*np.pi/16)
    for i in range(W*4):
        for y in range(16):
            v = y-w1[i]
            a[y, i] = 0 if v < 0 else 3 if v < 1.2 else 2 if v < 3 else (1 if ((i+int(3*np.sin(y))) % 8 < 5) else 2 if y % 4 else 3)
            b[y, i] = 0 if v < 0 else 3 if v < 1 else 2 if v < 2 else (1 if (i+y*3) % 8 else 2)
    a = np.where(a == 0, 0, a)
    strip(L, (19, 20), 1.25, a, b, (6, 6), (14, 4), maxn=18)
    a = np.zeros((32, W*4), int); b = a.copy(); g = 14+6*noise(W*4, 21, ((2, 1), (4, .7), (7, .4)))
    for i in range(W*4):
        for y in range(32):
            v = y-g[i]
            if v >= 0: a[y, i] = 2 if v < 1.6 else (1 if v > 5 or (i*7+y*3) % 5 else 2); b[y, i] = 2 if v < 1.2 else (1 if (i*5+y*7) % 13 else 3)
    for k in range(9):      # coral branches and sea weed
        i0 = rnd.randrange(W*4); H = 8+rnd.random()*8
        for q in range(int(H)):
            for s in ((0,) if q < H*.35 else (-1, 1)):
                i = int(i0+s*(q-H*.35)*.5+.8*math.sin(q)) % (W*4); y = int(g[i0]-q+2)
                if 0 < y < 32: a[y, i] = 3; b[y, i] = 3 if q > H*.6 else 2; a[y, (i+1) % (W*4)] = 1 if a[y, (i+1) % (W*4)] == 0 else a[y, (i+1) % (W*4)]
    a[0] = b[0] = 0
    strip(L, (21, 24), 1.75, a, b, (2, 6), (8, 5), maxn=40)
    for r in (21, 22, 23, 24): L.rowc[0][r] = 8|7; L.rowc[1][r] = 8|3
    # terrain
    terrain(L, 'isle', 't1a', 14, 7, TL, TS, 74)
    terrain(L, 'arch', 't1b', 11, 9, TL, TS, 52, fill=(0, 0), thr=(.2, .16))
    # only in one world: gates
    def gate(seed, col): return None
    # enemies
    L.typ('GULL', E.gull(), (1, 1), 'VEL -1.9 0\nSIN 3 2\ng:\nWAIT 90\nFIRE 1 1\nGOTO g', ticks=6, dim=0, hp=1, score=2)
    L.typ('GULLD', E.gull(), (1, 1), 'VEL -1.5 0.9\nWAIT 50\nVEL -1.5 -0.9\nWAIT 50\nVEL -2.2 0\nWAIT 200\nEND', ticks=6, dim=0, hp=1, score=2)
    L.typ('JELLY', E.jelly(), (13, 13), 'VEL -0.8 0.6\nj:\nWAIT 30\nVEL -0.8 -0.7\nWAIT 30\nVEL -0.8 0.7\nGOTO j', ticks=8, dim=1, hp=2, score=3)
    L.typ('NAUT', E.nautilus(), (8, 14), 'VEL -1.3 0\nn:\nWAIT 40\nAIM 0\nWAIT 40\nFIRE 0 1\nVEL -1.3 0\nGOTO n', ticks=6, hp=3, score=4, fl=16)
    L.typ('PUFF', E.puffer(), (10, 3), 'VEL -0.8 0\nSIN 1 2\np:\nWAIT 80\nFIRE 3 0\nGOTO p', ticks=8, hp=4, score=5)
    L.typ('ANEM', E.anemone(), (4, 5), 'a:\nWAIT 70\nFIRE 0 1\nGOTO a', ticks=8, hp=4, score=5, fl=8)
    L.typ('RAY', E.ray(), (14, 3), 'VEL -0.9 0\nSIN 1 3\nr:\nWAIT 60\nFIRE 2 1\nGOTO r', siz=1, ticks=8, hp=16, score=20, die=1, fl=16)
    L.typ('EYE', [np.zeros((21, 12), int)], (1, 1), 'e:\nWAIT 60\nIFDIM 1 e2\nFIRE 2 1\nWAIT 50\nFIRE 0 2\nGOTO e\ne2:\nFIRE 3 1\nWAIT 40\nFIRE 7 1\nGOTO e', fl=8|3)
    # map
    c = 70
    for nm, r in (('isle', 10), ('arch', 9), ('isle', 3), ('arch', 9), ('isle', 7), ('isle', 11), ('arch', 9), ('isle', 2), ('isle', 11), ('arch', 5), ('isle', 9), ('arch', 9), ('isle', 3), ('isle', 11), ('arch', 9), ('isle', 6), ('arch', 9), ('isle', 11), ('isle', 2)):
        L.put(c, r, nm); c += rnd.choice((24, 28, 32))
    end = c+10
    q = 48
    seq = [('GULL', [90, 90, 90, 90]), ('GULL', [150]*4), ('JELLY', [70, 100, 130]), ('NAUT', [100]), ('GULLD', [70]*5), ('PUFF', [120]), ('JELLY', [140, 110, 80, 60]), ('NAUT', [150, 80]),
           ('RAY', [100]), ('GULL', [70, 110, 150]), ('JELLY', [90]*4), ('PUFF', [80, 150]), ('GULLD', [60]*6), ('NAUT', [120, 60]), ('RAY', [130]), ('JELLY', [60, 90, 120, 150]), ('GULL', [80]*5), ('PUFF', [100, 140]), ('NAUT', [70, 130]), ('RAY', [90])]
    i = 0
    while q < end-20:
        nm, ys = seq[i % len(seq)]; L.wave(q, nm, ys, 3 if nm != 'PUFF' else 8); q += len(ys)*3+(16 if nm in ('RAY', 'PUFF') else 10); i += 1
    L.call(end+42, 0)
    boss(L, 1, ([6]*3+[4]*4+[10]*5+[8]*6+[2]*4+[9]*3, [0]*4+[11]*2+[0]*13+[11]*2+[0]*4), [(60, 0, 0.6875), (60, 0, -0.6875), (50, -0.6875, 0), (50, 0, 0.6875), (50, 0.6875, 0), (50, 0, -0.6875)],
         [(0, 3, 5, 5)], [(0, 4, 5, 7)], 150, 24, 129, [('EYE', 4, 40)])
    std(L)
    from songs import SONGS
    L.songs = [SONGS['coral'](), SONGS['boss']()]
    return L
