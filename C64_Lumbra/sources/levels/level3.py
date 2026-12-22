# 3 TEMPEST SEA: storm above the waves / the deep below them
from lvl import *
def build():
    L = Level(3, 'TEMPEST SEA'); base(L); rnd = random.Random(33)
    TL, TS = (11, 12, 0), (11, 5, 3); TL = (11, 12, 1); L.d22, L.d23 = (11, 11), (12, 5)
    L.mr = (0, 16); L.par = (.5, .25); L.ymin, L.ymax = 50, 196; L.mc1 = (11, 0); L.mc2 = (1, 1); L.shotc = (7, 7); L.shipc = (14, 10); L.ghost = (6, 6); L.bul = (7, 13)
    L.sky = ([0]*5+[11]*5+[12]*5+[15]*2+[6]*8, [14]*3+[14]*2+[6]*12+[0]*8)
    x = np.arange(64); far = np.zeros((8, 64), bool); h = 4+3*noise(64, 5)
    for i in x: far[int(max(0, h[i])):, i] = 1
    yy, xx = np.mgrid[0:24, 0:64]; mid = np.zeros((24, 64), bool); h = 10+7*noise(64, 9, ((1, 1), (3, .5)))
    for i in x: mid[int(max(0, h[i])):, i] = 1
    weed = np.zeros((24, 64), bool)
    for k in range(9):
        x0 = rnd.randrange(64); H = rnd.randrange(8, 23)
        for y in range(H):
            xq = int(x0+2*math.sin(y*.5+k)); weed[23-y, xq % 64] = 1; weed[23-y, (xq+1) % 64] = 1
            if y % 4 == 0: weed[23-y, (xq+2) % 64] = weed[23-y, (xq-1) % 64] = 1
    rain = mid.copy()
    layers(L, (far, np.zeros_like(far)), (rain, weed))
    for r, k in ((12, 0), (13, 1), (14, 2), (15, 3)): L.bgb[r] = 0x80 | k*8
    L.rowc = ([8|1]*12+[6]+[0]*3+[8|1]*9, [8|3]*12+[4]+[0]*3+[8|3]*9)
    W = 32
    def waves(H, base, amp, per, sd, a3):
        a = np.zeros((H, W*4), int); b = a.copy(); X = np.arange(W*4); w = base+amp*np.sin(X*2*np.pi/per)+amp*.4*np.sin(X*4*np.pi/per+1)
        for i in X:
            for y in range(H):
                v = y-w[i]
                if v >= 0: a[y, i] = 3 if v < 1.3 else 2 if v < 3.2 else (1 if (y*5+i*3) % 16 < 13 else 2); b[y, i] = 0
        return a, b
    # four water layers with growing speed: light = waves, shadow = sea ground
    a, _ = waves(16, 4, 2.4, 32, 1, 0); b = np.zeros_like(a)
    for i in range(W*4):
        for y in range(16):
            if (i+y*3) % 32 == 0 or ((i*3+y) % 64 == 7): b[y, i] = 3
    b[0] = 0
    strip(L, (17, 18), 1.0, a, b, (14, 6), (3, 14), maxn=26)
    a, _ = waves(16, 4, 2.6, 32, 2, 0); b = np.zeros_like(a); g = 9+4*noise(W*4, 7)
    for i in range(W*4):
        for y in range(16):
            if y > g[i]: b[y, i] = 2 if y-g[i] < 1.4 else 1
    strip(L, (19, 20), 1.25, a, b, (6, 11), (14, 12), maxn=34)
    a, _ = waves(32, 4, 3.0, 64, 3, 0); b = np.zeros_like(a); g = 11+6*noise(W*4, 17, ((2, 1), (3, .6)))
    for i in range(W*4):
        for y in range(32):
            if y > g[i]: b[y, i] = 2 if y-g[i] < 1.3 else (1 if (i*3+y*5) % 11 else 3)
    a[0] = b[0] = 0
    strip(L, (21, 24), 1.75, a, b, (6, 9), (3, 5), maxn=46)
    for r in range(17, 25): L.rowc[0][r] = 8|1; L.rowc[1][r] = 8|3
    terrain(L, 'ship', 't3a', 16, 9, TL, TS, 62, fill=(0, 0), thr=(.16, .16))
    terrain(L, 'rock', 't3b', 10, 8, TL, TS, 34, fill=(1, 1), thr=(.13, .2))
    L.typ('BIRD', E.stormbird(), (14, 14), 'VEL -2.3 0\nSIN 4 2\nb:\nWAIT 200\nGOTO b', ticks=4, dim=0, hp=1, score=2)
    L.typ('BOLT', E.cloud(), (15, 14), 'VEL -0.8 0\nSIN 1 1\nc:\nWAIT 60\nSFX THUNDER\nFIRE 4 3\nWAIT 10\nFIRE 0 3\nGOTO c', ticks=8, dim=0, hp=5, score=6, fl=16)
    L.typ('FISH', E.fish(), (5, 13), 'VEL -1.6 0\nSIN 2 2\nf:\nWAIT 200\nGOTO f', ticks=4, dim=1, hp=1, score=2)
    L.typ('SQUID', E.squid(), (10, 10), 'VEL -1.6 0.4\ns:\nWAIT 34\nVEL -0.5 -0.5\nWAIT 20\nFIRE 0 1\nVEL -2 0.6\nGOTO s', ticks=6, dim=1, hp=3, score=5, fl=16)
    L.typ('MINE', E.mine(), (12, 11), 'VEL -1 0\nSIN 1 1\nm:\nWAIT 120\nFIRE 3 0\nGOTO m', ticks=8, hp=4, score=4)
    L.typ('WHALE', E.whale(), (14, 6), 'VEL -0.8 0\nSIN 1 2\nw:\nWAIT 50\nFIRE 7 1\nWAIT 40\nFIRE 1 2\nGOTO w', siz=1, ticks=8, hp=24, score=30, die=1, fl=16)
    blank = [np.zeros((21, 12), int)]
    L.typ('LAMP', E.mine(), (7, 1), 'l:\nWAIT 60\nIFDIM 1 l2\nFIRE 0 2\nWAIT 12\nFIRE 0 2\nGOTO l\nl2:\nFIRE 7 1\nWAIT 30\nGOTO l', ticks=4, fl=8|3)
    L.typ('MOUTH', blank, (1, 1), 'm:\nWAIT 90\nIFDIM 1 m2\nSPAWN FISHB -10 0\nWAIT 20\nSPAWN FISHB -10 10\nGOTO m\nm2:\nFIRE 6 2\nGOTO m', fl=8|3) if 0 else None
    L.typ('FISHB', E.fish(), (3, 13), 'VEL -1.4 0\nHOMEY 20\nWAIT 40\nHOMEY 20\nWAIT 40\nVEL -2.2 0\nWAIT 200\nEND', ticks=4, hp=2, score=3)
    L.typ('MOUTH', blank, (1, 1), 'm:\nWAIT 90\nIFDIM 1 m2\nSPAWN FISHB 246 0\nWAIT 20\nSPAWN FISHB 246 10\nGOTO m\nm2:\nFIRE 6 2\nGOTO m', fl=8|3)
    c = 66
    for k in range(16):
        nm, r = (('rock', 9), ('ship', 8), ('rock', 0), ('rock', 9), ('ship', 7), ('rock', 1), ('rock', 9), ('ship', 1))[k % 8]
        L.put(c, r, nm); 
        if k % 3 == 2: L.put(c+4, 9, 'rock')
        c += rnd.choice((26, 30, 34))
    end = c+4; q = 46; i = 0
    seq = [('BIRD', [80]*5), ('FISH', [110, 130, 90]), ('BOLT', [66]), ('SQUID', [100]), ('MINE', [90, 150]), ('BIRD', [140, 100, 60, 100]), ('FISH', [80]*5), ('SQUID', [140, 80]), ('WHALE', [110]), ('BOLT', [60, 80]), ('MINE', [120, 70]), ('BIRD', [110]*6), ('FISH', [150, 120, 90, 60])]
    while q < end-20:
        nm, ys = seq[i % len(seq)]; L.wave(q, nm, ys, 3 if nm not in ('BOLT', 'MINE') else 8); q += len(ys)*3+(20 if nm == 'WHALE' else 11); i += 1
    L.call(end+42, 0)
    boss(L, 3, ([0]*6+[11]*5+[0]*8+[11]*3+[0]*3, [6]*9+[0]*2+[6]*7+[0]*7), [(80, -0.59375, 0.53125), (80, 0.59375, -0.53125), (40, 0, 0), (60, -0.90625, 0), (60, 0.90625, 0), (50, 0, 0.59375), (50, 0, -0.59375)],
         [(0, 7, 7, 11)], [(0, 7, 7, 11), (0, 2, 2, 4)], 260, 24, 153, [('LAMP', 0, 14), ('MOUTH', 24, 70)])
    # lightning in the light world
    std(L, frame='''        lda dim
        bne _nl
        lda l_fl
        beq _new
        dec l_fl
        lda l_fl
        and #2
        beq +
        lda #$81
+       sta skyfl
        jmp _nl2
_new    jsr random
        cmp #1
        bcs _nl
        lda genc
        and #1
        beq _nl
        lda #7
        sta l_fl
        lda #SFX_THUNDER
        jsr sfx_start
_nl     lda novat
        bne _nl2
        sta skyfl
_nl2''', extra='l_fl .byte 0')
    from songs import SONGS
    L.songs = [SONGS['storm'](), SONGS['boss']()]
    return L
