# sprites that every level uses: ship, bullets, capsules, explosions
from gfx import *
import random
def ship(t, sh):
    """t: tilt -1, 0, 1; sh: 1 = shadow form"""
    c = Cv(); y = 10.5
    if not sh:
        c.poly([(1, y-7+t*2), (6, y-7+t*2), (13, y-1), (13, y+1), (3, y+1)], .30 if t >= 0 else .5)     # upper wing
        c.poly([(1, y+7+t*2), (6, y+7+t*2), (13, y+1), (13, y-1), (3, y-1)], .30 if t <= 0 else .5)
        c.poly([(3, y-3), (12, y-3.6), (18, y-2), (24, y+.4), (18, y+2.2), (11, y+3.4), (3, y+2.6)], .55, (0, -.09))
        c.ell(13.5, y-1.4, 4, 1.8, 0, lum=.95)
        c.line([(2, y-7+t*2), (6.5, y-7+t*2)], 1.6, .9); c.line([(2, y+7+t*2), (6.5, y+7+t*2)], 1.6, .9)
        c.poly([(0, y-1.6), (4, y-1.6), (4, y+1.6), (0, y+1.6)], .95)
    else:
        c.poly([(0, y-9+t*2), (9, y-5+t), (15, y-1), (6, y)], .5, (.05, 0))
        c.poly([(0, y+9+t*2), (9, y+5+t), (15, y+1), (6, y)], .5, (.05, 0))
        c.poly([(3, y-9+t*2), (9, y-5+t), (6, y-3)], .2); c.poly([(3, y+9+t*2), (9, y+5+t), (6, y+3)], .2)
        c.ell(12, y, 9, 3.2, 0, lum=.2)
        c.poly([(14, y-2.6), (24, y), (14, y+2.6)], .5)
        c.ell(13, y, 3.4, 1.7, 0, lum=.95); c.poly([(1, y-1.2), (5, y-1.2), (5, y+1.2), (1, y+1.2)], .95)
    return c.out()
def bullet(k):
    c = Cv(); r = 3.6 if k == 0 else 3.0
    c.ell(12, 10.5, r+.6, r, lum=.5); c.ell(12, 10.5, r*.55, r*.5, lum=.95)
    return c.out(cover=.4)
def capsule(kind, k):
    c = Cv(); c.ell(12, 10.5, 11, 9.4, base=.45); c.ell(12, 10.5, 8, 6.8, lum=.2)
    if kind == 'P':     # weapon: arrow
        c.poly([(7+k, 6), (13+k, 6), (18+k, 10.5), (13+k, 15), (7+k, 15), (11.5+k, 10.5)], .95)
    else:               # energy: heart-like cell
        r = 1 + .12*k
        c.poly([(12, 16*r-1), (6.5, 10.5), (6.5, 7), (10, 5.6), (12, 7.6), (14, 5.6), (17.5, 7), (17.5, 10.5)], .95)
    return c.out()
def boom(k, n, big):
    """fire ball that bursts into fragments"""
    w, h = (48, 42) if big else (24, 21); c = Cv(w, h); rnd = random.Random(7 if big else 3)
    t = k/(n-1); cx, cy = w/2, h/2; R = min(cx, cy)*(.45+.55*t**.6)
    m = 15 if big else 8
    for i in range(m):
        a = i*2.399; d = R*(.15+.85*((i+.5)/m)**.6)*(.55+.45*t); s = R*(.62-.40*t)*(.8+.4*rnd.random())
        x, y = cx+math.cos(a)*d, cy+math.sin(a)*d*.92
        if t < .75: c.ell(x, y, s*1.12, s, lum=.5 if t < .55 else .2)
        else: c.ell(x, y, s*.9, s*.75, lum=.5 if i % 2 else .2)
    if t < .7:
        for i in range(m):
            a = i*2.399+.4; d = R*(.6*((i+.5)/m)**.6)*(.4+.6*t); s = R*(.42-.35*t)
            c.ell(cx+math.cos(a)*d, cy+math.sin(a)*d*.92, s*1.1, s, lum=.95)
    if t > .35:         # hole in the middle
        r = R*(t-.3)*1.05; c.ell(cx+1, cy-1, r, r*.9, cut=True)
        for i in range(10 if big else 6):       # sparks
            a = i*1.7+.3; d = R*(.75+.25*rnd.random()); q = 1.8 if big else 1.3
            c.ell(cx+math.cos(a)*d, cy+math.sin(a)*d*.9, q, q*.8, lum=.95)
    return c.out(cover=.35)
def spark(k):
    c = Cv(); r = (7, 9)[k]
    for i in range(8):
        a = i*math.pi/4 + k*.4; q = r if i % 2 == 0 else r*.6
        c.line([(12, 10.5), (12+math.cos(a)*q, 10.5+math.sin(a)*q*.9)], 2.6-k*1.0, .95, .8)
    if k == 0: c.ell(12, 10.5, 3.4, 3, lum=.95)
    return c.out(cover=.3)
def add(L):
    """common sprites and types into a level"""
    pre = [ship(t, 0) for t in (0, -1, 1)] + [ship(t, 1) for t in (0, -1, 1)]
    from lum import spr_bytes
    fr = pre + [bullet(0), bullet(1), capsule('P', 0), capsule('P', 1), capsule('E', 0), capsule('E', 1)]
    ex = [boom(k, 6, 0) for k in range(6)]; sp = [spark(0), spark(1)]
    for i, f in enumerate(fr + ex + sp): L.pool[40+i] = spr_bytes(f)
    for i in range(8): L.pool[32+i] = bytes(63)
    big = [boom(k, 5, 1) for k in range(5)]
    L.typ('EXB', big, (7, 10), 'WAIT 15\nEND', siz=1, ticks=3, fl=3, id=2)
    L.typ('EXS', (52, 6), (7, 14), 'WAIT 15\nEND', ticks=2, fl=3, id=1)
    pk = 'VEL -0.8 0\nSIN 2 2\np%s:\nWAIT 250\nGOTO p%s'
    L.typ('PPOW', (48, 2), (7, 7), pk % ('w', 'w'), ticks=8, fl=4, id=3)
    L.typ('PEN', (50, 2), (13, 13), pk % ('e', 'e'), ticks=8, fl=4, id=4)
    L.typ('SPARK', (58, 2), (1, 1), 'WAIT 5\nEND', ticks=2, fl=3, id=5)
    L.typ('NOVA', (L.types['EXB']['spr'], 5), (1, 1), 'WAIT 15\nEND', siz=1, ticks=3, fl=3, id=6)
if __name__ == '__main__':
    f = [ship(t, 0) for t in (0, -1, 1)] + [ship(t, 1) for t in (0, -1, 1)] + [bullet(0), bullet(1), capsule('P', 0), capsule('P', 1), capsule('E', 0), capsule('E', 1)]
    f += [boom(k, 6, 0) for k in range(6)] + [spark(0), spark(1)]
    show(f, [(11, 14, 1)]*3+[(0, 4, 3)]*3+[(11, 10, 1)]*2+[(11, 7, 1)]*2+[(11, 13, 1)]*2+[(2, 8, 7)]*8, '../build/p_common.png', 12)
    show([boom(k, 5, 1) for k in range(5)], (2, 8, 7), '../build/p_big.png', 8, per=5)
