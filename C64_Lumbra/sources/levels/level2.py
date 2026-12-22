# 2 CLOCKWORK FOUNDRY: brass machine / molten furnace; gears turn, pistons block only one world
from lvl import *
def build():
    L = Level(2, 'CLOCKWORK FOUNDRY'); base(L); rnd = random.Random(22)
    TL, TS = (9, 8, 7), (2, 8, 7); L.d22, L.d23 = (9, 2), (8, 8)
    L.mr = (3, 20); L.par = (.5, .25); L.ymin, L.ymax = 72, 204; L.mc1 = (11, 0); L.mc2 = (1, 7); L.shotc = (1, 3); L.shipc = (14, 14); L.ghost = (12, 11); L.bul = (13, 7)
    L.sky = ([0]*3+[11]*5+[12]*6+[11]*7+[0]*4, [0]*3+[0]*5+[9]*6+[2]*3+[0]*4+[0]*4)
    far = np.zeros((8, 64), bool); 
    for i in range(64):
        if i % 16 in (3, 4, 5, 11, 12): far[:, i] = 1
        if i % 32 in (20, 21): far[2:6, i] = 1
    yy, xx = np.mgrid[0:24, 0:64]; mid = np.zeros((24, 64), bool)
    def gear(cx, cy, r, n):
        for o in (-64, 0, 64):
            d = np.hypot(xx-cx-o, yy-cy); a = np.arctan2(yy-cy, xx-cx-o); R = r+1.6*(np.sin(a*n) > 0)
            mid[(d < R) & (d > r*.55)] = 1; mid[d < r*.2] = 1; mid[(d < r*.6) & ((np.abs(np.sin(a*2)) < .25))] = 1
    gear(14, 12, 9.5, 9); gear(38, 15, 7, 7); gear(55, 9, 6.4, 6)
    layers(L, (far, far), (mid, mid))
    for r, k in ((9, 0), (10, 1), (11, 2), (12, 3)): L.bgb[r] = 0x80 | k*8
    L.rowc = ([8|7]*9+[0]+[0]*3+[8|7]*8+[8|7]*4, [8|7]*9+[4]+[0]*3+[8|7]*8+[8|7]*4)
    # strips: gear rack above, conveyor and cogs below
    W = 32
    def cogs(H, cy, r, n, step, up):
        a = np.zeros((H, W*4), int); b = a.copy(); Y, X = np.mgrid[0:H, 0:W*4]
        for c in range(0, W*4, step):
            for o in (-W*4, 0, W*4):
                dx = (X-c-o-step/2)*2; dy = Y-cy; d = np.hypot(dx, dy); an = np.arctan2(dy, dx); R = r+2.2*(np.sin(an*n) > 0)
                m = d < R; a[m] = 1; b[m] = 1; q = d < r*.86; a[q] = 2; b[q] = 2; q = (d < r*.86) & (dy < -.3*r-dx*.4); a[q] = 3; b[(d < r*.5)] = 3; q = d < r*.34; a[q] = 1; q = d < r*.16; a[q] = 3; b[q] = 1
        return a, b
    a, b = cogs(24, 6, 14, 10, 32, 1)
    for y in range(3): a[y] = (1, 3, 2)[y]; b[y] = (1, 3, 2)[y]
    a[23] = b[23] = 0
    strip(L, (0, 2), 1.25, a, b, (9, 2), (8, 8), maxn=44)
    a, b = cogs(32, 24, 15, 11, 32, 0)
    for y in range(3, 10):
        for i in range(W*4): a[y, i] = 3 if y == 3 else 1 if y in (4, 9) else (2 if (i//2+y) % 8 < 5 else 1); b[y, i] = 3 if y == 3 else (1 if (i//2+y) % 8 < 5 else 3)
    a[0:2] = 0; b[0:2] = 0
    strip(L, (21, 24), 1.5, a, b, (9, 2), (8, 8), maxn=52)
    terrain(L, 'plat', 't2a', 16, 6, TL, TS, 58, thr=(.13, .16))
    # pistons: solid only in one world
    p = pics.quant(pics.load('t2b'), pics.bbox(pics.load('t2b')), 4, 12, TL, thr=.13, fill=True); s = pics.quant(pics.load('t2bs'), pics.bbox(pics.load('t2bs'), .2), 4, 12, TS, thr=.2, fill=True)
    art(L, 'pistA', p, np.zeros_like(p), TL, TS, (1, 0), .2); L.obj('pistAu', np.asarray(L.objs[L.objn['pistA']]))
    art(L, 'pistB', np.zeros_like(s), s, TL, TS, (0, 1), .2)
    # enemies
    L.typ('COG', E.cog(), (8, 7), 'VEL -1.7 0\nSIN 3 3\nc:\nWAIT 200\nGOTO c', ticks=4, hp=2, score=3)
    L.typ('BULB', E.bulb(), (7, 7), 'VEL -1.1 0\nb:\nWAIT 50\nHOMEY 14\nFIRE 0 1\nWAIT 30\nVEL -1.1 0\nGOTO b', ticks=4, dim=0, hp=2, score=4)
    L.typ('FLAME', E.flame(), (2, 10), 'VEL -1.5 0\nSIN 2 3\nf:\nWAIT 60\nFIRE 1 2\nGOTO f', ticks=4, dim=1, hp=2, score=4)
    L.typ('MOUSE', E.mouse(), (12, 15), 'VEL -2.1 0\nWAIT 60\nVEL 0.6 0\nWAIT 40\nFIRE 2 1\nVEL -2.6 0\nWAIT 200\nEND', ticks=4, hp=3, score=5, fl=16)
    L.typ('BOMB', E.bomb(), (5, 13), 'VEL -1 0\nb1:\nWAIT 90\nFIRE 3 1\nGOTO b1', ticks=8, hp=5, score=6)
    L.typ('ROBOT', E.robot(), (8, 14), 'VEL -0.8 0\nr:\nWAIT 40\nFIRE 2 1\nWAIT 40\nHOMEY 8\nFIRE 0 2\nWAIT 40\nVEL -0.8 0\nGOTO r', siz=1, ticks=8, hp=20, score=25, die=1, fl=16)
    blank = [np.zeros((21, 12), int)]
    L.typ('CORE', blank, (1, 1), 'e:\nWAIT 40\nIFDIM 1 e2\nFIRE 7 1\nWAIT 60\nFIRE 3 0\nGOTO e\ne2:\nFIRE 0 3\nWAIT 24\nFIRE 0 3\nWAIT 24\nFIRE 0 3\nWAIT 50\nGOTO e', fl=8|3)
    L.typ('CLAW', E.cog(), (15, 10), 'w:\nWAIT 100\nIFRND 128 w\nSPAWN BOMB 0 0\nGOTO w', ticks=2, fl=8|3)
    c = 64
    for k in range(15):
        t = k % 5
        if t == 0: L.put(c, 14, 'plat'); L.put(c+4, 3, 'plat')
        elif t == 1: L.put(c+2, 3, 'pistA'); L.put(c+2, 9, 'pistB') if k > 5 else None
        elif t == 2: L.put(c, rnd.choice((8, 9)), 'plat')
        elif t == 3: L.put(c+2, 9, 'pistB'); L.put(c+16, 3, 'pistA')
        else: L.put(c, 15, 'plat'); L.put(c+20, 3, 'pistB')
        c += rnd.choice((30, 34))
    end = c+6; q = 46; i = 0
    seq = [('COG', [100, 100, 100]), ('BULB', [90, 150]), ('FLAME', [110, 150, 80]), ('MOUSE', [120]), ('COG', [160]*4), ('BOMB', [130]), ('BULB', [80, 120, 160]), ('ROBOT', [110]), ('FLAME', [90, 130, 170]), ('MOUSE', [90, 160]), ('COG', [90, 130, 170]), ('BOMB', [100, 160])]
    while q < end-20:
        nm, ys = seq[i % len(seq)]; L.wave(q, nm, ys, 3 if nm not in ('BOMB', 'MOUSE') else 7); q += len(ys)*3+(20 if nm == 'ROBOT' else 12); i += 1
    L.call(end+42, 0)
    boss(L, 2, ([0]*2+[11]*3+[0]*15+[11]*3+[0]*2, [0]*4+[0]*17+[2]*2+[8]*2), [(70, 0, 0.5), (40, -0.8125, 0), (70, 0, -0.5), (40, 0.8125, 0), (30, 0, 0)],
         [(0, 5, 10, 9)], [(0, 6, 10, 10)], 300, 20, 168, [('CORE', 50, 60), ('CLAW', 4, 96)])
    # the gears of the middle layer turn: 3 pictures would be too much, so their hubs blink with the beat
    std(L, frame='''        lda frame
        and #15
        bne +
        lda CHL+C_TER*8+3
        eor #$55
        sta CHL+C_TER*8+3
+''')
    from songs import SONGS
    L.songs = [SONGS['clock'](), SONGS['boss']()]
    return L
