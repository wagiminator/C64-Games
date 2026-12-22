# 4 INK WORLD: ink on white paper / chalk on a black board. Scribbled walls are drawn and rubbed out
from lvl import *
def build():
    L = Level(4, 'INK WORLD'); base(L); rnd = random.Random(44)
    TL, TS = (11, 15, 0), (11, 15, 1); L.d22, L.d23 = (11, 11), (15, 15)
    L.mr = (2, 20); L.par = (.5, .25); L.ymin, L.ymax = 60, 206; L.mc1 = (0, 11); L.mc2 = (1, 1); L.shotc = (2, 3); L.shipc = (6, 13); L.ghost = (15, 11); L.bul = (2, 7)
    L.sky = ([1]*25, [0]*2+[0]*19+[0]*4)
    # sketched hills: only outlines and hatching
    far = np.zeros((8, 64), bool); h = 4+3*noise(64, 4)
    for i in range(64):
        far[int(h[i]), i] = 1; far[min(7, int(h[i])+1), i] = 1
    mid = np.zeros((24, 64), bool); h = 9+7*noise(64, 12, ((1, 1), (2, .6)))
    for i in range(64):
        y0 = int(h[i]); y1 = int(h[(i+1) % 64])
        for y in range(min(y0, y1), max(y0, y1)+2):
            if 0 <= y < 24: mid[y, i] = 1
        for y in range(y0+2, 24):
            if (i*2+y) % 9 == 0 and y < y0+12: mid[y, i] = 1
    layers(L, (far, far), (mid, mid))
    for r, k in ((15, 0), (16, 1), (17, 2), (18, 3)): L.bgb[r] = 0x80 | k*8
    L.rowc = ([8|0]*15+[3]+[6]*3+[8|0]*6, [8|1]*15+[4]+[5]*3+[8|1]*6)
    W = 32; Y, X = np.mgrid[0:16, 0:W*4]
    a = np.zeros((16, W*4), int); a[5] = a[13] = 1; a[:, 60:62] = 0; b = np.zeros_like(a); b[14] = 2; b[15] = 1
    for k in range(4): x0 = 10+k*32; yy, xx = np.mgrid[0:16, 0:W*4]; d = np.hypot((xx-x0)*2, yy-8); a[d < 4.5] = 3; a[d < 2.5] = 0; 
    strip(L, (0, 1), .5, a, b, (3, 9), (14, 8), maxn=20)
    a = np.zeros((32, W*4), int); b = a.copy(); g = 11+5*noise(W*4, 31, ((2, 1), (3, .8), (6, .4)))
    for i in range(W*4):
        for y in range(32):
            v = y-g[i]
            if 0 <= v < 2: a[y, i] = 3; b[y, i] = 3
            elif v >= 2:
                if (i+y) % 8 == 0 or (v > 8 and (i-y) % 8 == 0): a[y, i] = 1; b[y, i] = 1
                if (y % 8) == 7: a[y, i] = 2 if a[y, i] == 0 else a[y, i]
    for k in range(10):     # grass strokes
        i0 = rnd.randrange(W*4)
        for q in range(7):
            i = (i0+q//3) % (W*4); y = int(g[i0]-q)
            if y > 0: a[y, i] = 3; b[y, i] = 2
    a[0] = b[0] = 0
    strip(L, (21, 24), 1.5, a, b, (11, 11), (3, 6), maxn=50)
    for r in range(21, 25): L.rowc[0][r] = 8|0; L.rowc[1][r] = 8|1
    for r in (0, 1): L.rowc[0][r] = 8|2
    terrain(L, 'castle', 't4a', 14, 9, TL, TS, 56, white=(1, 0), thr=(.13, .3), fill=(0, 0), minpx=26)
    terrain(L, 'tree', 't4b', 12, 10, TL, TS, 60, white=(1, 0), thr=(.13, .3), fill=(0, 0), minpx=26)
    # the scribbled wall: one tile, animated by the level code, solid only when finished
    S = L.ntile; L.tiles['wall'] = S; L.ntile += 1; L.chl[S] = bytes([0x5f, 0xf5, 0xdd, 0x77, 0x7d, 0xd7, 0xf5, 0x5f]); L.chs[S] = bytes([0xf5, 0x5f, 0x77, 0xdd, 0xd7, 0x7d, 0x5f, 0xf5]); L.al[S] = 0x88; L.as_[S] = 0x89
    L.obj('wall', np.full((9, 3), S)); L.data += 'WALLC = %d\nl_wl .byte %s\nl_ws .byte %s\n' % (S, ','.join(str(x) for x in L.chl[S]), ','.join(str(x) for x in L.chs[S]))
    L.typ('PLANE', E.plane(), (15, 14), 'VEL -2.2 0.3\nWAIT 40\nVEL -1.8 -0.9\nWAIT 30\nVEL -2.4 0.6\nWAIT 200\nEND', ticks=6, dim=0, hp=1, score=2)
    L.typ('BLOT', E.blot(), (0, 12), 'VEL -0.9 0\nSIN 2 2\nb:\nWAIT 70\nFIRE 3 0\nGOTO b', ticks=6, hp=4, score=5, fl=16)
    L.typ('PENCIL', E.pencil(), (7, 10), 'VEL -0.6 0\nWAIT 40\nHOMEY 30\nWAIT 30\nHOMEY 30\nWAIT 30\nVEL -3.4 0\nWAIT 200\nEND', ticks=4, hp=3, score=4)
    L.typ('SCRIB', E.scribble(), (2, 13), 'VEL -1.4 0\nSIN -3 3\ns:\nWAIT 60\nFIRE 0 1\nGOTO s', ticks=4, dim=1, hp=2, score=4)
    L.typ('ERASER', E.eraser(), (10, 4), 'VEL -1 0.8\ne:\nWAIT 40\nVEL -1 -0.8\nWAIT 40\nFIRE 2 1\nVEL -1 0.8\nGOTO e', ticks=6, hp=5, score=6)
    L.typ('DOODLE', E.doodle(), (3, 13), 'VEL -0.8 0\nSIN 2 3\nd:\nWAIT 50\nFIRE 7 1\nGOTO d', siz=1, ticks=8, hp=24, score=30, die=1, fl=16)
    L.typ('NIB', [np.zeros((21, 12), int)], (1, 1), 'n:\nWAIT 40\nIFDIM 1 n2\nSPAWN BLOT2 0 0\nWAIT 60\nFIRE 0 2\nGOTO n\nn2:\nFIRE 7 2\nWAIT 40\nFIRE 0 3\nGOTO n', fl=8|3)
    L.typ('BLOT2', E.blot(), (0, 12), 'VEL -1.4 1.2\nACC 0 -3\nWAIT 90\nFIRE 3 1\nEND', ticks=6, hp=3, score=3)
    c = 66
    for k in range(16):
        t = k % 6
        if t in (0, 3): L.put(c, 6 if t else 9, 'castle')
        elif t in (1, 4): L.put(c, 10, 'tree')
        else: L.put(c+4, 2, 'wall'); L.put(c+4, 11, 'wall') if k > 6 else None
        if t == 3: L.put(c+16, 2, 'wall')
        c += rnd.choice((26, 30))
    end = c+4; q = 46; i = 0
    seq = [('PLANE', [70, 90, 110, 130]), ('BLOT', [120]), ('SCRIB', [90, 130, 160]), ('PENCIL', [110]), ('PLANE', [150, 120, 90, 60]), ('ERASER', [80]), ('DOODLE', [110]), ('SCRIB', [100]*4), ('PENCIL', [80, 150]), ('BLOT', [70, 150]), ('PLANE', [100]*6), ('ERASER', [120, 60])]
    while q < end-20:
        nm, ys = seq[i % len(seq)]; L.wave(q, nm, ys, 3 if nm not in ('BLOT', 'ERASER', 'PENCIL') else 8); q += len(ys)*3+(20 if nm == 'DOODLE' else 11); i += 1
    L.call(end+42, 0)
    boss(L, 4, ([1]*6+[15]*1+[1]*5+[15]*1+[1]*5+[15]*1+[1]*6, [0]*25), [(50, -0.8125, 0.40625), (50, 0.8125, -0.40625), (40, 0, 0.8125), (40, -0.8125, 0), (40, 0.8125, 0), (40, 0, -0.8125)],
         [(0, 4, 15, 7)], [(0, 4, 15, 7)], 380, 27, 119, [('NIB', 0, 56)])
    std(L, frame='''        lda genc                ; the wall is drawn (light) while it is rubbed out (shadow)
        and #31
        cmp #8
        bcc _in
        cmp #16
        bcc _on
        cmp #24
        bcc _out
        bcs _off
_in     tax                     ; one more line
        lda l_wl,x
        sta CHL+WALLC*8,x
        lda #0
        sta CHS+WALLC*8,x
        beq _wd
_out    and #7
        tax
        lda #0
        sta CHL+WALLC*8,x
        lda l_ws,x
        sta CHS+WALLC*8,x
        jmp _wd
_on     lda #$88
        sta attrl+WALLC
        lda #$09
        sta attrs+WALLC
        bne _wd
_off    lda #$08
        sta attrl+WALLC
        lda #$89
        sta attrs+WALLC
_wd''')
    from songs import SONGS
    L.songs = [SONGS['ink'](), SONGS['boss']()]
    return L
