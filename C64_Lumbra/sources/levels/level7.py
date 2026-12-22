# 7 DAWN: the ending. Night turns into day, the star rises again
from lvl import *
from font import FONT
def build():
    L = Level(7, 'DAWN'); base(L); rnd = random.Random(77)
    L.d22, L.d23 = (9, 9), (8, 8); L.terc = (1, 1); L.mr = (0, 16); L.par = (.5, .25); L.ymin, L.ymax = 50, 180
    L.sky = ([0]*25, [0]*25); L.shipc = (14, 14); L.shotc = (1, 1); L.ghost = (11, 11)
    far = np.zeros((8, 64), bool); mid = np.zeros((24, 64), bool); h = 5+2*noise(64, 41)
    for i in range(64): far[int(max(0, h[i])):, i] = 1
    h = 13-9*np.maximum(0, noise(64, 23, ((1, 1), (2, .8))))
    for i in range(64):
        if h[i] < 12.9: mid[int(h[i])+6:, i] = 1
    layers(L, (far, far), (mid, mid))
    for r, k in ((13, 0), (14, 1), (15, 2), (16, 3)): L.bgb[r] = 0x80 | k*8
    L.rowc = ([1]*13+[6]+[0]*3+[8|1]*8, [1]*13+[6]+[0]*3+[8|1]*8)
    W = 32; X = np.arange(W*4)
    def waves(H, base, amp, per, k):
        a = np.zeros((H, W*4), int); w = base+amp*np.sin(X*2*np.pi/per)+amp*.4*np.sin(X*4*np.pi/per+k)
        for i in X:
            for y in range(H):
                v = y-w[i]
                if v >= 0: a[y, i] = 3 if v < 1.3 else 2 if v < 3 else (1 if (y*5+i*3) % 16 < 12 else 2)
        return a
    a = waves(16, 4, 2, 32, 1); strip(L, (17, 18), 1.0, a, a, (4, 6), (10, 14), maxn=20)
    a = waves(16, 4, 2.4, 32, 2); strip(L, (19, 20), 1.25, a, a, (6, 6), (14, 14), maxn=20)
    a = waves(32, 5, 3, 64, 3); a[0] = 0; strip(L, (21, 24), 1.75, a, a, (6, 6), (3, 14), maxn=40)
    g8 = lambda c: bytes(FONT[(ord(c)-32)*8:(ord(c)-32)*8+8])
    T = lambda c: 0 if c == ' ' else L.tile(g8(c), g8(c), 1, 1)
    SQ = L.tile(bytes([255]*8), bytes([255]*8), 1, 1)
    BIG = {'L': ("#...", "#...", "#...", "#...", "####"), 'U': ("#..#", "#..#", "#..#", "#..#", ".##."), 'M': ("#...#", "##.##", "#.#.#", "#...#", "#...#"), 'B': ("###.", "#..#", "###.", "#..#", "###."), 'R': ("###.", "#..#", "###.", "#.#.", "#..#"), 'A': (".##.", "#..#", "####", "#..#", "#..#")}
    rows = [' '.join(BIG[c][r] for c in 'LUMBRA') for r in range(5)]; L.obj('big', [[SQ if ch == '#' else 0 for ch in r] for r in rows]); L.put(58, 3, 'big')
    texts = ['THE HEART IS SILENT.', 'THE TEAR IS CLOSING.', 'LIGHT NEEDS SHADOW.', 'SHADOW NEEDS LIGHT.', 'MADE FOR THE COMMODORE 64', 'PICTURES:  BORN WITH HIGGSFIELD', 'WAGIMINATOR.GITHUB.IO', 'NO STAR WAS HARMED  -  ONE WAS MENDED', 'AND YOU?  YOU FLEW IN BOTH WORLDS.', 'LOOK AHEAD ...']
    c = 98
    for i, t in enumerate(texts):
        L.obj('t%d' % i, [[T(ch) for ch in t]]); L.put(c, (4, 8, 5, 9, 3, 10)[i % 6], 't%d' % i); c += len(t)+8
    import common as C
    L.typ('ALLY', [C.ship(0, 1)], (4, 4), 'VEL 1.4 0\nWAIT 120\nVEL 0 0\nSIN 1 2\na:\nWAIT 200\nGOTO a', fl=3)
    L.typ('GULL', E.gull(), (1, 1), 'VEL -1.1 0\nSIN 2 2\ng:\nWAIT 200\nGOTO g', ticks=8, fl=3)
    L.typ('GULL2', E.gull(), (15, 15), 'VEL -0.7 0.1\ng:\nWAIT 200\nGOTO g', ticks=10, fl=3)
    for k in range(9): L.wave(150+k*32, rnd.choice(('GULL', 'GULL2')), [rnd.randrange(60, 150) for _ in range(rnd.randrange(1, 4))], 5)
    end = c+36; L.call(end, 0)
    # stages of the sky: night -> dawn -> day
    ST = [[0]*25, [0]*10+[6]*7+[0]*8, [0]*6+[6]*6+[4]*5+[0]*8, [0]*3+[6]*6+[4]*5+[2]*3+[0]*8, [6]*5+[4]*5+[2]*4+[8]*3+[6]*8, [6]*4+[4]*4+[10]*5+[7]*4+[6]*8, [14]*5+[14]*3+[15]*3+[10]*3+[7]*3+[6]*8, [14]*6+[3]*4+[15]*2+[7]*5+[14]*2+[6]*6]
    L.data += 'l_st\n' + '\n'.join('        .byte ' + ','.join(map(str, s)) for s in ST) + '\n'
    # the star
    w = h_ = 16; Y, X2 = np.mgrid[0:128, 0:64]; dx = (X2-31.5)*2; dy = Y-63.5; d = np.hypot(dx, dy); an = np.arctan2(dy, dx)
    ray = 47+13*np.maximum(0, np.cos(an*12))**.6; v = np.where(d < 40, 3.4-(d/40)**2*1.5, np.where(d < ray, 1.35-(d-40)/20*.5, 0)); v = np.where((d >= 40) & (d < 43), 0, v)
    sun = dither(v); sun = np.where(sun == 3, 3, sun); m, cl, cs, n0 = pics.boss(sun, sun)
    boss(L, 0, ([14]*5+[3]*4+[15]*3+[7]*5+[8]+[14]+[6]*2+[14]+[6]*3, [0]*25), [(255, 0, -.45), (110, 0, -.45), (110, 0, 0)]+[(255, 0, 0)]*8, [], [], 999, 180, 255, solid=False, clip=17,
         data=(m, cl, cs, (8, 7, 1), (8, 7, 1)))
    std(L, init='''        jsr l_nohud
        lda #1
        sta noshift
        lda #0
        sta l_ti
        sta l_sg
        sta l_tj
        lda #24
        sta t4
        lda #0
        sta t5
        lda #90
        sta t6
        lda #%d
        jsr spawn_at''' % L.types['ALLY']['id'], frame='''        lda #255                ; no shots in peace time
        sta firet
        lda bossact
        beq _sky
        jmp _sea
_sky    lda frame
        and #7
        bne +
        inc l_ti
        lda l_ti
        cmp #54
        bcc +
        lda #0
        sta l_ti
        lda l_sg
        cmp #7
        bcs +
        inc l_sg
        ; new sky
        lda #<l_st
        sta p0
        lda #>l_st
        sta p0+1
        ldx l_sg
-       lda p0
        clc
        adc #25
        sta p0
        bcc _n1
        inc p0+1
_n1     dex
        bne -
        ldy #24
-       lda (p0),y
        sta lc_sky,y
        dey
        bpl -
        lda #1
        sta zdirty
+       jmp _fe
_sea    ; reflections of the star on the water, end of the scene
        lda frame
        and #7
        bne +
        lda bo_ph
        cmp #2
        bcc +
        jsr random
        and #7
        tax
        lda l_wc,x
        pha
        jsr random
        and #7
        tay
        pla
        sta lc_sky+17,y
        lda #1
        sta zdirty
        inc l_ti
        bne +
        inc l_tj
        lda l_tj
        cmp #1
        bne +
        lda #2
        sta gmode
+
_fe''', bossf='''        rts''', extra='''l_nohud ldx #0
-       lda #0
        jsr hud_chr
        cpx #48
        bne -
        lda #0
        sta hudd
        rts
l_ti    .byte 0
l_tj    .byte 0
l_sg    .byte 0
l_wc    .byte 6,14,6,7,6,8,14,7''')
    # the star rises in the middle instead of coming from the right
    L.code = L.code.replace('l_mkp   ldy #0 ', '''l_mkp   lda #96
        sta bo_x
        sta bo_px
        lda #0
        sta bo_xh
        sta bo_vxi
        sta bo_vxf
        lda #0
        sta l_ti
        jsr l_nohud
        ldy #0 ''')
    from songs import SONGS
    L.songs = [SONGS['end']()]
    return L
