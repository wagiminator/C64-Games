# helpers to build levels: terrain pictures, strips, bosses, standard code
import numpy as np, math, random, os
import pics
from lum import *
from gfx import *
import common, enemies as E
from music import Song
def terrain(L, name, img, w, h, colsL, colsS, maxn=70, solid=(1, 1), white=(0, 0), thr=(.13, .13), fill=(1, 1), cov=.45, flip=False, minpx=7):
    """picture pair -> map object. cols = (d022, d023, d800 < 8)"""
    q = []
    for i, (suf, cols) in enumerate((('', colsL), ('s', colsS))):
        a = pics.load(img+suf); a = a[:, ::-1] if flip else a
        q.append(pics.quant(a, pics.bbox(a, thr[i], white[i]), w, h, cols, thr=thr[i], white=white[i], fill=fill[i]))
    m, cl, cs, n0 = pics.boss(q[0], q[1], maxn, minpx)
    L.obj(name, tiles(L, m, cl, cs, colsL, colsS, solid, cov)); print('   %s: %d -> %d tiles' % (name, n0, len(cl)))
def cover(b): return sum(1 for x in b for s in (0, 2, 4, 6) if x >> s & 3)/32
def tiles(L, m, cl, cs, colsL, colsS, solid=(1, 1), cov=.45):
    L.terc = (8 | colsL[2], 8 | colsS[2])
    codes = [L.tile(a, b, (8 | colsL[2]) | (0x80 if solid[0] and cover(a) > cov else 0), (8 | colsS[2]) | (0x80 if solid[1] and cover(b) > cov else 0)) for a, b in zip(cl, cs)]
    return np.vectorize(lambda v: codes[v-48] if v else 0)(m)
def art(L, name, a, b, colsL, colsS, solid=(1, 1), cov=.45):
    """object from two arrays h*8 x w*4"""
    m, cl, cs, n0 = pics.boss(np.asarray(a), np.asarray(b), 999) if False else _raw(a, b)
    L.obj(name, tiles(L, m, cl, cs, colsL, colsS, solid, cov))
def _raw(a, b):
    cl, cs = pics.chars(np.asarray(a)), pics.chars(np.asarray(b)); u = {}; h, w = len(cl), len(cl[0]); m = np.zeros((h, w), int)
    for r in range(h):
        for c in range(w):
            k = (cl[r][c], cs[r][c])
            if any(k[0]) or any(k[1]): m[r, c] = u.setdefault(k, 48+len(u))
    return m, [k[0] for k in u], [k[1] for k in u], len(u)
def strip(L, rows, spd, a, b, d22, d23, maxn=None):
    """a, b: arrays (rows*8) x (W*4), W = 32 or 64"""
    m, cl, cs, n0 = pics.boss(np.asarray(a), np.asarray(b), maxn or 999)
    codes = [L.tile(x, y, 8, 8) for x, y in zip(cl, cs)]
    g = np.vectorize(lambda v: codes[v-48] if v else 0)(m); assert g.shape == (rows[1]-rows[0]+1, a.shape[1]//4) and a.shape[1]//4 in (32, 64), g.shape
    L.bands.append(dict(r=rows, spd=spd, g=g, d22=d22, d23=d23)); return n0
def layers(L, far, mid):
    """hires parallax: far = (light 8x64, shadow), mid = (light 24x64, shadow) bool arrays"""
    li, sh = [], []
    for g, out in ((0, li), (1, sh)):
        for a in (far[g], mid[g][:8], mid[g][8:16], mid[g][16:]):
            for c in range(8): out.append(hi_char(a[:, c*8:c*8+8]))
    L.bgchars(li, sh)
def noise(n, seed, octs=((1, 1), (2, .5), (4, .25))):
    """periodic noise -1..1 of length n"""
    r = random.Random(seed); x = np.arange(n)/n*2*np.pi; y = np.zeros(n)
    for f, a in octs: y += a*np.sin(f*x+r.random()*6.28)+a*.6*np.sin((f+1)*x+r.random()*6.28)
    return y/np.abs(y).max()
BAYER = pics.BAY
def dither(v):
    """value 0..3 (float) -> 0..3 with ordered dither"""
    h, w = v.shape; yy, xx = np.mgrid[0:h, 0:w]; return np.clip(np.floor(v + BAYER[yy % 4, (xx*1) % 4] + .5), 0, 3).astype(int)
FXCH = [((0,0,0,0x3f,0x3f,0,0,0), (0,0,0,0xfe,0xff,0,0,0)), ((0,0,0x7f,0xff,0xff,0x7f,0,0), (0,0,0xf0,0xfe,0xfe,0xf0,0,0)),
        ((0x07,0x1e,0x38,0x70,0x70,0x38,0x1e,0x07), (0,)*8), ((0x1f,0x7c,0xf0,0xe1,0xe1,0xf0,0x7c,0x1f), (0,0,0,0x80,0x80,0,0,0))]
def base(L):
    for i, p in enumerate(FXCH):
        for k in (0, 1): L.chl[33+i*2+k] = L.chs[33+i*2+k] = bytes(p[k])
    common.add(L)
def boss(L, n, sky, path, weakL, weakS, hp, y0, ex, parts=(), solid=True, data=None, clip=25):
    """weak: list of rectangles (c0, r0, c1, r1) inclusive; sky: (25 light, 25 shadow); path (frames, vx, vy)"""
    m, cl, cs, colL, colS = data or pics.get_boss(n); h, w = m.shape; L.boss = dict(w=w, h=h)
    al = [(8 | colL[2]) | (0x80 if solid else 0) for _ in cl]; as_ = [(8 | colS[2]) | (0x80 if solid else 0) for _ in cs]
    for at, rects, chs in ((al, weakL, cl), (as_, weakS, cs)):
        for i, ch in enumerate(chs):
            if cover(ch) < .3: at[i] &= 0x7f
        for c0, r0, c1, r1 in rects:
            for r in range(r0, r1+1):
                for c in range(c0, c1+1):
                    if m[r, c]: at[m[r, c]-48] |= 0xc0
    M = np.zeros((h+4, w+4), int); M[2:-2, 2:-2] = m
    by = lambda l: '        .byte ' + ','.join('$%02x' % (int(x) & 255) for x in l)
    sh = 0
    while hp >> sh > 24: sh += 1
    d = ['l_bd  .byte %d,%d\n        .word l_bmap\n        .byte %d\n        .word l_bcl,l_bcs,l_bal,l_bas,l_bpath,l_bsky' % (w+4, h+4, len(cl)),
         by([8 | colL[2], 8 | colS[2], colL[0], colS[0], colL[1], colS[1], hp & 255, hp >> 8, max(1, sh), y0, ex]), '        .word l_brow\n        .byte %d' % clip]
    L.bdef = '\n'.join(d)
    o = ['l_brow'] + ['        .word l_bmap+%d' % (r*(w+4)) for r in range(h+4)] + ['l_bmap'] + [by(r) for r in M]
    o += ['l_bcl'] + [by(c) for c in cl] + ['l_bcs'] + [by(c) for c in cs] + ['l_bal', by(al), 'l_bas', by(as_), 'l_bsky', by(sky[0]), by(sky[1]), 'l_bpath']
    o += [by([f, round(vx*32), round(vy*32)]) for f, vx, vy in path] + ['        .byte 0']
    o += ['l_parts'] + ['        .byte %d,%d,%d' % (L.types[t]['id'], dx, dy) for t, dx, dy in parts] + ['        .byte 0']
    L.data += '\n'.join(o) + '\n'
STD = '''
l_frame jsr events
        {frame}
        lda bossact
        beq +
        jmp boss_frame
+       rts
l_boss  cmp #$ff
        beq l_mkp
        cmp #0
        beq +
        {call}
        rts
+       lda #1
        sta bossact
        jmp boss_start
l_mkp   ldy #0                  ; parts that move with the boss
-       lda l_parts,y
        beq +
        pha
        lda bo_x
        clc
        adc #24
        sta t4
        lda bo_xh
        adc #0
        sta t5
        lda l_parts+1,y
        bmi _neg
        clc
        adc t4
        sta t4
        bcc _p
        inc t5
        bne _p
_neg    clc
        adc t4
        sta t4
        bcs _p
        dec t5
_p      lda bo_y
        clc
        adc #47
        adc l_parts+2,y
        sta t6
        pla
        sty l_py
        jsr spawn_at
        ldy l_py
        iny
        iny
        iny
        bne -
+       rts
l_py    .byte 0
'''
def std(L, frame='', call='', init='', shift='', bossf='', extra=''):
    L.code = STD.format(frame=frame, call=call) + 'l_init\n%s\n        rts\nl_shift\n%s\n        rts\nl_bossf\n%s\n        rts\n%s\n' % (init, shift, bossf, extra)
MUZ = [np.zeros((21, 12), int)]
