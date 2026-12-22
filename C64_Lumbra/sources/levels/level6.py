# 6 THE SEAM: both worlds at the same time, divided by a moving line. The shadow twin
from lvl import *
def build():
    L = Level(6, 'THE SEAM'); base(L); rnd = random.Random(66); L.both = 1
    TL, TS = (11, 4, 1), (9, 8, 7); L.d22, L.d23 = (11, 9), (4, 8)
    L.mr = (0, 21); L.par = (.25, .25); L.ymin, L.ymax = 50, 214; L.mc1 = (11, 9); L.mc2 = (1, 1); L.shotc = (3, 2); L.shipc = (14, 6); L.ghost = (11, 11); L.bul = (13, 0)
    L.sky = ([0]*25, [8]*4+[7]*17+[8]*4)
    far = np.zeros((8, 64), bool); mid = np.zeros((24, 64), bool); m2 = mid.copy(); f2 = far.copy()
    for k in range(7): far[rnd.randrange(8), rnd.randrange(64)] = 1
    for k in range(16): y, x = rnd.randrange(1, 23), rnd.randrange(1, 63); mid[y, x] = 1; (mid.__setitem__(([y-1, y+1, y, y], [x, x, x-1, x+1]), 1) if k % 5 == 0 else None)
    yy, xx = np.mgrid[0:24, 0:64]
    for cx, cy, r in ((12, 14, 6), (18, 16, 7), (26, 15, 5), (48, 8, 5), (54, 9, 6), (60, 8, 4)): m2 |= ((xx-cx)/1.6)**2+(yy-cy)**2 < (r*.72)**2
    f2[3:5] = np.sin(np.arange(64)*2*np.pi/32) > .3
    layers(L, (far, f2), (mid, m2))
    for r, k in ((3, 0), (4, 1), (5, 2), (6, 3), (14, 1), (15, 2), (16, 3)): L.bgb[r] = 0x80 | k*8; L.bgp[r] = 3 if r > 10 else 0
    L.rowc = [[8|1]*25, [8|7]*25]
    for r in (3, 4, 5, 6, 14, 15, 16): L.rowc[0][r] = (6, 3, 4)[r % 3]; L.rowc[1][r] = 1
    W = 32; a = np.zeros((24, W*4), int); b = a.copy(); g = 9+6*np.abs(noise(W*4, 3, ((4, 1), (7, .8), (11, .5)))); 
    for i in range(W*4):
        t = (i % 16); peak = 3+abs(t-8)*1.5+(4 if (i//16) % 2 else 0)
        for y in range(24):
            if y > peak: a[y, i] = 3 if t < 8 and y-peak < 3 else (2 if t < 8 else 1); b[y, i] = a[y, i]
    a[0] = b[0] = 0
    strip(L, (22, 24), 1.5, a, b, (11, 9), (4, 8), maxn=40)
    terrain(L, 'crys', 't6a', 14, 7, TL, TS, 66); terrain(L, 'pillar', 't6b', 8, 11, TL, TS, 60)
    L.typ('SHARD', E.shard(), (14, 6), 'VEL -2.2 0\nSIN 3 2\ns:\nWAIT 200\nGOTO s', ticks=4, hp=1, score=2)
    L.typ('ORBIT', E.orbit(), (3, 2), 'VEL -1.2 0\nSIN 4 2\no:\nWAIT 50\nFIRE 3 0\nGOTO o', ticks=4, hp=4, score=5, fl=16)
    L.typ('EYEB', E.eye(), (4, 5), 'VEL -1 0\ne:\nWAIT 40\nHOMEY 20\nWAIT 30\nFIRE 2 1\nVEL -1 0\nGOTO e', ticks=8, hp=4, score=5)
    L.typ('WRAITH', E.wraith(), (12, 0), 'VEL -1.4 0\nw:\nWAIT 30\nAIM 1\nWAIT 40\nFIRE 0 2\nVEL -1.4 0\nGOTO w', ticks=6, hp=3, score=4)
    L.typ('SERAPH', E.seraph(), (10, 2), 'VEL -0.8 0\nSIN 2 3\ns:\nWAIT 40\nFIRE 7 1\nWAIT 40\nFIRE 0 3\nGOTO s', siz=1, ticks=6, hp=26, score=35, die=1, fl=16)
    import common as C
    tw = [flipx(C.ship(t, 1)) for t in (0, 0)]
    L.typ('TWIN', tw, (4, 2), 'VEL -1.2 0\nWAIT 60\nVEL 0 0\nt:\nCALL l_twin\nWAIT 2\nIFRND 12 tf\nGOTO t\ntf:\nFIRE 0 2\nGOTO t', hp=60, score=50, die=2, fl=32)
    L.typ('ALLY', [C.ship(0, 1)], (4, 2), 'a:\nCALL l_ally\nWAIT 2\nGOTO a', fl=3)
    L.typ('HEART', [np.zeros((21, 12), int)], (1, 1), 'h:\nWAIT 34\nFIRE 7 1\nWAIT 34\nFIRE 3 1\nWAIT 34\nFIRE 0 3\nWAIT 10\nFIRE 0 3\nWAIT 10\nFIRE 2 3\nGOTO h', fl=8|3)
    L.typ('GUARD', E.eye(), (4, 5), 'g:\nWAIT 70\nFIRE 0 2\nGOTO g', ticks=8, hp=16, score=20, die=1, fl=8)
    c = 60
    for k in range(18):
        t = k % 5
        if t == 0: L.put(c, 14, 'crys')
        elif t == 1: L.put(c, 0, 'pillar')
        elif t == 2: L.put(c, 11, 'pillar')
        elif t == 3: L.put(c, 1, 'crys')
        else: L.put(c, 0, 'pillar'); L.put(c+14, 11, 'pillar')
        c += rnd.choice((24, 28))
    end = c+4; q = 46; i = 0; tw = (end-46)//2+46
    seq = [('SHARD', [90]*5), ('WRAITH', [70, 150]), ('ORBIT', [110]), ('EYEB', [130, 80]), ('SHARD', [150, 120, 90, 60]), ('WRAITH', [110, 60, 160]), ('SERAPH', [110]), ('ORBIT', [80, 150]), ('EYEB', [100, 160])]
    while q < end-20:
        if tw-10 < q < tw+44: q = tw+44
        nm, ys = seq[i % len(seq)]; L.wave(q, nm, ys, 3 if nm not in ('ORBIT', 'EYEB') else 8); q += len(ys)*3+(20 if nm == 'SERAPH' else 11); i += 1
    L.at(tw, 'TWIN', 120); L.call(tw+42, 1)
    L.call(end+42, 0)
    boss(L, 6, ([0]*3+[11]*2+[0]*5+[4]*5+[0]*5+[11]*2+[0]*3, [9]*3+[8]*4+[7]*3+[1]*5+[7]*3+[8]*4+[9]*3), [(50, -0.65625, 0.40625), (50, -0.65625, -0.40625), (50, 0.65625, -0.40625), (50, 0.65625, 0.40625), (30, 0, 0), (60, 0, 0.59375), (60, 0, -0.59375)],
         [(0, 5, 9, 9)], [(0, 5, 9, 9)], 600, 40, 151, [('HEART', 50, 50), ('GUARD', 246, 10), ('GUARD', 246, 88)])
    std(L, init='''        lda #12
        sta l_sm
        lda #0
        sta l_fp
        sta l_ph
        sta l_np
        sta l_al''', shift='''        lda #0                  ; no wave from the ship: the halves change places
        sta irx
        lda l_fp
        eor #1
        sta l_fp''', call='''        lda #1                  ; the twin gives up: ally
        sta l_al
        ldx #NOB-1
-       lda ob_t,x
        cmp #%d
        beq _tw
        dex
        bpl -
_noa    lda #60
        sta t4
        lda #0
        sta t5
        lda py
        sta t6
        lda #%d
        jsr spawn_at
        lda #3
        sta wlev
        sta wlev+1
        lda #8
        ora hudd
        sta hudd
        rts
_tw     lda ob_x,x
        sta t4
        lda ob_xh,x
        sta t5
        lda ob_y,x
        sta t6
        lda #0
        sta ob_t,x
        lda #%d
        jsr spawn_at
        lda #SFX_POWER
        jsr sfx_start
        jmp _noa''' % (L.types['TWIN']['id'], L.types['ALLY']['id'], 5), frame='''        ; ---- rows that changed the side in the last frame get their colours
        ldx l_np
        beq +
-       dex
        stx l_i
        ldy l_pn,x
        jsr recolor_row
        ldx l_i
        bne -
        stx l_np
+       ; the line moves like a slow wave
        inc l_ph
        lda l_ph
        lsr
        lsr
        clc
        adc #64                 ; (16 pixel sine)
        tay
        lda sintab,y
        cmp #$80
        ror
        clc
        adc #12
        sta l_sm
        lda l_ph                ; every second frame is enough
        lsr
        bcs _sd
        ldy #0
_sl     lda #0
        cpy l_sm
        rol                     ; 1 = below the line
        eor l_fp
        cmp rdim,y
        beq _sn
        sta rdim,y
        ldx l_np
        tya
        sta l_pn,x
        inx
        stx l_np
        stx zdirty
        cpx #4
        bcs _sd
_sn     iny
        cpy #25
        bne _sl
_sd     ; the world of the ship is the one it flies in
        lda syy
        sec
        sbc #50
        lsr
        lsr
        lsr
        tay
        lda rdim,y
        cmp dim
        beq +
        sta dim
        tax
        lda lc_mc1,x
        sta vb25
        lda lc_mc2,x
        sta vb26
        lda #8
        ora hudd
        sta hudd
+''', extra='''l_sm    .byte 0
l_fp    .byte 0
l_ph    .byte 0
l_np    .byte 0
l_i     .byte 0
l_al    .byte 0
l_pn    .fill 4,0
l_twin  ; the twin mirrors the ship
        lda ob_y,x
        cmp py
        beq _x
        bcc +
        dec ob_y,x
        dec ob_y,x
        jmp _x
+       inc ob_y,x
        inc ob_y,x
_x      lda #<300
        sec
        sbc pxl
        sta t0
        lda #>300
        sbc pxh
        sta t1
        lda t1
        bne _r
        lda t0
        cmp #180
        bcs _r
        lda #180
        sta t0
_r      ; slowly towards the mirrored column
        lda ob_x,x
        cmp t0
        lda ob_xh,x
        sbc t1
        bcs +
        inc ob_x,x
        bne _e
        inc ob_xh,x
_e      rts
+       lda ob_x,x
        bne +
        dec ob_xh,x
+       dec ob_x,x
        rts
l_ally  lda pst
        bne _e2
        lda pxl
        sec
        sbc #10
        sta ob_x,x
        lda pxh
        sbc #0
        sta ob_xh,x
        lda py
        clc
        adc #26
        sta ob_y,x
_e2     rts''')
    from songs import SONGS
    L.songs = [SONGS['seam'](), SONGS['boss']()]
    return L
