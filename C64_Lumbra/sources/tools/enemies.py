# procedurally animated enemies: every function returns a list of frames
from gfx import *
import random
sin, cos, pi = math.sin, math.cos, math.pi
def F(n, fn, w=24, h=21, **k):
    out = []
    for i in range(n):
        c = Cv(w, h); fn(c, i/n*2*pi, i); out.append(c.out(**k))
    return out
def sm(fn, **k): return F(4, fn, **k)
def bg(fn, n=4, **k): return F(n, fn, 48, 42, **k)
# ---------------------------------------------------------------- 1 coral sky
def jelly():
    def f(c, t, i):
        r = 9.2+1.6*sin(t); h = 7.5-1.4*sin(t)
        for k in range(4):
            x = 5+k*4.6; c.line([(x, 10), (x+1.6*sin(t+k), 14.5), (x-1.4*sin(t+k), 20)], 2.2, .5 if k % 2 else .95, 1.4)
        c.ell(12, 9.5, r, h, base=.45); c.poly([(0, 10.8), (24, 10.8), (24, 13.4), (0, 13.4)], 0) if 0 else None
        c.ell(8.6, 9, 2, 2, lum=.05); c.ell(15.4, 9, 2, 2, lum=.05); c.ell(12, 4.4, 4, 1.3, lum=.95)
    return sm(f)
def gull():
    def f(c, t, i):
        w = 8*sin(t)
        c.poly([(9, 10), (16, 10), (22, 10-w), (17, 7-w*.9)], .3)
        c.ell(12, 11, 8.5, 3.6, lum=.6); c.ell(5.5, 9.6, 3.8, 3, lum=.95); c.poly([(3, 9), (3, 12), (-1, 11)], .1)
        c.poly([(19, 9), (24, 6.5), (24, 13), (19, 12.6)], .3); c.poly([(7, 11), (15, 11), (19, 11-w*1.25), (12, 11-w*1.2)], .95)
        c.ell(5, 9.2, 1.1, 1.1, lum=.05)
    return sm(f)
def nautilus():
    def f(c, t, i):
        c.ell(12, 10.5, 10, 9.4, base=.5)
        pts = [(12+cos(a+t)*(a*1.25), 10.5+sin(a+t)*(a*1.15)) for a in [k*.5 for k in range(1, 14)]]
        c.line(pts, 1.6, .06, 2.6); c.ell(12+6.5*cos(t+.6), 10.5+6*sin(t+.6), 1.8, 1.8, lum=.98)
    return sm(f)
def puffer():
    def f(c, t, i):
        r = 7+1.9*(1-cos(t))/1.4
        for k in range(8):
            a = k*pi/4+.2; c.line([(12+cos(a)*(r-1), 10.5+sin(a)*(r-1)), (12+cos(a)*(r+2.6), 10.5+sin(a)*(r+2.6))], 2.4, .95, .8)
        c.ell(12, 10.5, r, r*.94, base=.5); c.ell(8.4, 8.6, 2.6, 2.6, lum=.98); c.ell(7.8, 8.8, 1.2, 1.4, lum=.05); c.line([(6, 14), (10.5, 13.6)], 1.5, .05)
    return sm(f)
def anemone():
    def f(c, t, i):
        for k in range(5):
            x = 4+k*4; c.line([(12+(x-12)*.4, 16), (x+1.8*sin(t+k), 8), (x+3*sin(t+k+.6), 2.5)], 3.2, .5 if k % 2 else .9, 2)
        c.poly([(5, 12), (19, 12), (22, 21), (2, 21)], .4, (0, -.05)); c.ell(12, 13.5, 4, 2.4, lum=.95); c.ell(12, 13.5, 2, 1.3, lum=.05)
    return sm(f)
def ray():
    def f(c, t, i):
        w = 11*sin(t)
        c.poly([(16, 20), (34, 20), (40, 21-w*1.5), (26, 15-w*.8)], .25)
        c.line([(30, 22), (40, 23+2*sin(t+1)), (48, 21+4*sin(t))], 3, .3, 1)
        c.ell(20, 22, 16, 7, lum=None, base=.55); c.poly([(12, 23), (32, 23), (38, 22+w*1.6), (22, 27+w*.9)], .62, (-.02, .0))
        c.poly([(14, 24), (22, 24), (26, 24+w), (20, 25+w)], .95)
        c.ell(8, 20, 2.6, 2.6, lum=.98); c.ell(7.4, 20.2, 1.3, 1.5, lum=.05); c.poly([(4, 23), (0, 21), (2, 26), (8, 26)], .8)
    return bg(f)
# ---------------------------------------------------------------- 2 clockwork
def cog():
    def f(c, t, i):
        a0 = t/8
        for k in range(8):
            a = a0+k*pi/4; dx, dy = cos(a), sin(a); n = 2.2
            c.poly([(12+dx*6-dy*n, 10.5+dy*6+dx*n), (12+dx*10.6-dy*n*.7, 10.5+dy*10.2+dx*n*.7), (12+dx*10.6+dy*n*.7, 10.5+dy*10.2-dx*n*.7), (12+dx*6+dy*n, 10.5+dy*6-dx*n)], .5 if k % 2 else .7)
        c.ell(12, 10.5, 7.6, 7.2, base=.5); c.ell(12, 10.5, 3.6, 3.4, lum=.05); c.ell(12, 10.5, 1.8, 1.6, lum=.98)
    return sm(f)
def bulb():
    def f(c, t, i):
        w = 9*abs(cos(t))+2
        c.poly([(12-w, 1), (12+w, 1), (12+w, 3.2), (12-w, 3.2)], .95); c.line([(12, 2), (12, 6)], 2.4, .2)
        c.ell(12, 11.5, 7.4, 7, base=.55); c.ell(12, 11.5, 3, 3.6, lum=.98 if i % 2 else .6); c.poly([(8, 17), (16, 17), (14.5, 21), (9.5, 21)], .2)
        c.ell(8.6, 8.6, 1.7, 1.7, lum=.98)
    return sm(f)
def flame():
    def f(c, t, i):
        rnd = random.Random(i)
        for k in range(5):
            x = 4+k*4; h = 3+rnd.random()*7; c.poly([(x-3.4, 15), (x+3.4, 15), (x+rnd.random()*3-1, h)], .5)
        c.ell(12, 14, 9.4, 6.4, lum=.5); c.ell(12, 15, 6.4, 4.4, lum=.95); c.ell(8.6, 13.4, 1.8, 2.2, lum=.05); c.ell(15.4, 13.4, 1.8, 2.2, lum=.05); c.ell(12, 17.6, 2.6, 1.2, lum=.05)
    return sm(f)
def mouse():
    def f(c, t, i):
        a = t; c.ell(13, 13, 9.6, 6, base=.5); c.ell(5.4, 9, 3.2, 3.2, lum=.7); c.ell(5, 14, 1.4, 1.4, lum=.05); c.poly([(5, 13), (0, 16), (6, 17)], .8)
        c.line([(15, 8), (15, 4.6)], 2.2, .2); k = 5*cos(a); c.line([(15-k, 3.6), (15+k, 3.6)], 3, .95)
        c.ell(8, 18.6, 2.4, 2.2, lum=.1); c.ell(18, 18.6, 2.4, 2.2, lum=.1); c.line([(21, 13), (24, 10+2*sin(t))], 1.6, .5)
    return sm(f)
def bomb():
    def f(c, t, i):
        c.ell(12, 12, 8.6, 8, base=.35); c.poly([(8, 1), (16, 1), (14.4, 5), (9.6, 5)], .7); c.ell(12, 12, 3, 2.8, lum=.98 if i < 2 else .5)
        c.line([(4, 12), (20, 12)], 1.4, .7) if 0 else None
    return sm(f)
def robot():
    def f(c, t, i):
        s = 2*sin(t)
        c.poly([(18, 2), (24, 2), (24, 10), (18, 10)], .3); c.ell(27+s, 3-s*.3, 4, 3, lum=.95)
        c.poly([(10, 9), (38, 9), (42, 31), (8, 31)], .55, (-.012, -.02)); c.ell(20, 19, 8, 7.6, lum=.1); c.ell(20, 19, 6.2, 5.8, lum=.95)
        a = t; c.line([(20, 19), (20+5*cos(a), 19+5*sin(a))], 1.8, .05); c.line([(20, 19), (20+3.4*cos(a/4+1), 19+3.4*sin(a/4+1))], 2, .05)
        for y in (12, 28): c.line([(12, y), (38, y)], 1.4, .2)
        c.ell(34, 19, 3, 3, lum=.9 if i % 2 else .15)
        c.line([(9, 22), (3, 26+s), (0, 22+s)], 4, .7, 3); c.poly([(12, 31), (20, 31), (19, 38+s), (11, 38+s)], .3); c.poly([(28, 31), (36, 31), (37, 38-s), (29, 38-s)], .3)
        c.poly([(9, 38+s), (20, 38+s), (20, 42), (9, 42)], .7); c.poly([(28, 38-s), (39, 38-s), (39, 42), (28, 42)], .7)
    return bg(f)
# ---------------------------------------------------------------- 3 tempest sea
def stormbird():
    def f(c, t, i):
        w = 7*sin(t); c.poly([(8, 11), (17, 11), (24, 4-w), (12, 5-w)], .25); c.poly([(2, 11.5), (8, 8), (21, 11), (24, 15), (8, 14)], .5); c.poly([(8, 12), (17, 12), (22, 8+w*1.4), (11, 9+w*1.4)], .8)
        c.ell(6, 10.6, 1.4, 1.3, lum=.98)
    return sm(f)
def cloud():
    def f(c, t, i):
        s = .7*sin(t); c.ell(7, 12, 6.6+s, 5.4, base=.5); c.ell(17, 12, 6.4-s, 5.6, base=.5); c.ell(12, 8, 7, 6.2+s, base=.55)
        c.ell(8.6, 10, 1.6, 2, lum=.05); c.ell(14.6, 10, 1.6, 2, lum=.05); c.line([(9, 14.6), (14, 14.6)], 1.6, .05)
        if i % 2: c.line([(12, 16), (9.6, 18), (13, 18.4), (11, 21)], 1.8, .98)
    return sm(f)
def fish():
    def f(c, t, i):
        s = 4*sin(t); c.poly([(17, 10.5), (24, 5+s), (22, 10.5+s*.3), (24, 16+s)], .3); c.ell(10.5, 10.5, 9.8, 6, base=.5)
        c.poly([(9, 6), (15, 1.5), (17, 6.5)], .3); c.ell(6, 8.8, 2.2, 2.2, lum=.98); c.ell(5.5, 9, 1, 1.1, lum=.05); c.poly([(0, 11), (5, 12), (1.2, 14)], .05)
        c.line([(12, 7.6), (13.6, 10.6), (12, 13.6)], 1.3, .1)
    return sm(f)
def mine():
    def f(c, t, i):
        for k in range(8):
            a = k*pi/4+t/8; c.line([(12, 10.5), (12+10.6*cos(a), 10.5+9.8*sin(a))], 2.8, .7, 1.6)
        c.ell(12, 10.5, 7.4, 7, base=.35); c.ell(12, 10.5, 2.4, 2.2, lum=.98 if i % 2 else .3)
    return sm(f)
def squid():
    def f(c, t, i):
        for k in range(4):
            y = 6+k*3; c.line([(12, y), (18, y+2*sin(t+k)), (24, y-2*sin(t+k))], 2, .5 if k % 2 else .9, 1.2)
        c.ell(8, 10.5, 8, 6.6-.8*sin(t), base=.5); c.poly([(0, 10.5), (6, 4), (6, 17)], .3); c.ell(12, 8, 1.8, 1.8, lum=.98); c.ell(12, 13, 1.8, 1.8, lum=.98); c.ell(12.4, 8, .9, .9, lum=.05); c.ell(12.4, 13, .9, .9, lum=.05)
    return sm(f)
def whale():
    def f(c, t, i):
        s = 5*sin(t); c.poly([(36, 20), (48, 10+s), (45, 20+s*.6), (48, 30+s)], .3)
        c.ell(21, 21, 21, 13.5, base=.5); c.ell(17, 28, 16, 6.6, lum=.95)
        for k in range(5): c.line([(6+k*5.4, 25), (8+k*5.4, 33)], 1.3, .5)
        c.line([(0, 23), (12, 25)], 2, .05); c.ell(12, 17, 3, 3, lum=.98); c.ell(11.4, 17.2, 1.5, 1.6, lum=.05); c.poly([(20, 27), (30, 28), (26, 36+s*.6)], .3); c.ell(22, 9, 5, 1.6, lum=.95)
    return bg(f)
# ---------------------------------------------------------------- 4 ink world
def plane():
    def f(c, t, i):
        s = 2*sin(t); c.poly([(0, 11+s*.4), (24, 2-s), (17, 12)], .95); c.poly([(0, 11+s*.4), (17, 12), (12, 18+s)], .5); c.poly([(0, 11+s*.4), (17, 12), (24, 6-s*.4), (13, 11)], .05)
    return sm(f)
def blot():
    def f(c, t, i):
        rnd = random.Random(5)
        for k in range(9):
            a = k*.7; r = 7+2.4*sin(t+k*2.1); c.ell(12+cos(a)*r*.8, 10.5+sin(a)*r*.8, 3, 2.8, lum=.05)
        c.ell(12, 10.5, 7.4, 7, lum=.05); c.ell(9, 9, 2.6, 3, lum=.98); c.ell(15, 9, 2.6, 3, lum=.98); c.ell(8.6+sin(t), 9.6, 1.1, 1.3, lum=.05); c.ell(14.6+sin(t), 9.6, 1.1, 1.3, lum=.05); c.line([(8, 14.4), (12, 15.6), (16, 14.4)], 1.4, .6)
    return sm(f)
def pencil():
    def f(c, t, i):
        s = 1.6*sin(t); y = 10.5
        c.poly([(6, y-4+s*.3), (21, y-4-s), (21, y+4-s), (6, y+4+s*.3)], .5); c.poly([(6, y-1.4+s*.2), (21, y-1.4-s), (21, y+1.4-s), (6, y+1.4+s*.2)], .95); c.poly([(6, y-4), (0, y), (6, y+4)], .95); c.poly([(2.6, y-1.6), (-.6, y), (2.6, y+1.6)], .05); c.poly([(20, y-4-s), (24, y-4-s), (24, y+4-s), (20, y+4-s)], .1)
    return sm(f)
def scribble():
    def f(c, t, i):
        rnd = random.Random(i+20); pts = [(12+cos(k*1.3+t)*(3+k*.62+rnd.random()*2), 10.5+sin(k*1.3+t)*(2.6+k*.55+rnd.random()*2)) for k in range(12)]
        c.line(pts, 1.9, .05); c.ell(8.6, 9, 2.8, 2.8, lum=.98); c.ell(15.2, 9, 2.8, 2.8, lum=.98); c.ell(8.2, 9.4, 1.1, 1.2, lum=.05); c.ell(14.8, 9.4, 1.1, 1.2, lum=.05)
    return sm(f)
def eraser():
    def f(c, t, i):
        s = 2*sin(t); c.poly([(2, 5+s), (16, 3+s), (23, 8-s*.3), (22, 17), (8, 19+s*.4), (1, 13+s*.5)], .5, (-.02, -.04)); c.poly([(12, 3.6+s), (16, 3+s), (23, 8-s*.3), (22, 17), (18, 17.6)], .1)
        c.ell(5.6, 11, 1.7, 1.9, lum=.98); c.ell(10.4, 10.4, 1.7, 1.9, lum=.98); c.line([(5, 15), (10, 14.4)], 1.4, .05)
    return sm(f)
def doodle():
    def f(c, t, i):
        s = 2.4*sin(t)
        for k in range(6): c.line([(14+k*4, 12), (11+k*5, 3+s*(-1)**k)], 1.8, .05)
        c.ell(24, 22, 19, 14.5, lum=.05); c.ell(24, 22, 17, 12.6, lum=.95); c.ell(16, 18, 5, 5.6, lum=.05); c.ell(16, 18, 3.6, 4.2, lum=.98); c.ell(14.6+s*.4, 19, 1.6, 2, lum=.05)
        c.ell(30, 18, 4, 4.6, lum=.05); c.ell(30, 18, 2.7, 3.3, lum=.98); c.ell(29+s*.4, 19, 1.4, 1.7, lum=.05)
        c.poly([(10, 26), (36, 26), (32, 32+s), (15, 32+s)], .05)
        for k in range(5): c.poly([(12+k*4.6, 26), (15.4+k*4.6, 26), (13.7+k*4.6, 29.4)], .98)
        c.line([(14, 35), (12+s, 41)], 2.2, .05); c.line([(32, 35), (34-s, 41)], 2.2, .05)
    return bg(f)
# ---------------------------------------------------------------- 5 ready.
def floppy():
    def f(c, t, i):
        w = 10*abs(cos(t/2)) if 0 else 10; k = cos(t); x = 12; W = max(2.4, 10*abs(k))
        c.poly([(x-W, 1.5), (x+W, 1.5), (x+W, 19.5), (x-W, 19.5)], .1)
        if W > 4: c.ell(x, 10, W*.42, 3.8, lum=.5); c.ell(x, 10, W*.18, 1.6, lum=.98); c.poly([(x-W*.75, 3), (x+W*.75, 3), (x+W*.75, 5), (x-W*.75, 5)], .98); c.poly([(x-W*.14, 14.6), (x+W*.14, 14.6), (x+W*.14, 18.4), (x-W*.14, 18.4)], .5)
    return sm(f)
def stick():
    def f(c, t, i):
        a = 4.5*sin(t); c.poly([(3, 14), (21, 14), (23, 20.5), (1, 20.5)], .15); c.poly([(4.6, 15.2), (9, 15.2), (9, 18), (4.6, 18)], .55); c.line([(12, 15), (12+a, 5.5)], 3.4, .4); c.ell(12+a, 5, 4.6, 4.4, base=.6)
    return sm(f)
def quest():
    def f(c, t, i):
        s = 1.4*sin(t); c.line([(6, 7+s*.3), (7.6, 3.4), (12, 2), (16.6, 3.6), (17.6, 7), (15, 10), (12, 12), (12, 14)], 4.4, .6); c.ell(12, 18.6, 2.7, 2.3, lum=.95); c.line([(7.6, 3.4), (12, 2), (16, 3.4)], 1.6, .95)
    return sm(f)
def cursor():
    def f(c, t, i):
        k = (1, .8, .55, .8)[i]; W, H = 10*k+1, 9.6*k; c.poly([(12-W, 10.5-H), (12+W, 10.5-H), (12+W, 10.5+H), (12-W, 10.5+H)], .6); c.poly([(12-W*.6, 10.5-H*.6), (12+W*.6, 10.5-H*.6), (12+W*.6, 10.5+H*.6), (12-W*.6, 10.5+H*.6)], .95 if i % 2 == 0 else .1)
    return sm(f)
def bug():
    A = ["....#..#....", ".....##.....", ".#..####..#.", "..########..", "####.##.####", "..########..", ".##.####.##.", "#....##....#"]
    B_ = ["...#....#...", ".....##.....", "#...####...#", ".##########.", "..##.##.##..", "############", "..#.####.#..", "..#..##..#.."]
    out = []
    for g in (A, B_, A, B_):
        a = np.zeros((21, 12), int)
        for y, r in enumerate(g):
            for x, ch in enumerate(r):
                if ch == '#': a[2+y*2:4+y*2, x] = 2 if y > 2 else 3
        out.append(a)
    return out
def tape():      # 48x21
    def f(c, t, i):
        c.poly([(1, 1), (47, 1), (47, 20), (1, 20)], .15); c.poly([(5, 3), (43, 3), (43, 13), (5, 13)], .55)
        for x in (14, 34):
            c.ell(x, 8, 5, 4.4, lum=.95)
            for k in range(3): a = t/3+k*2.094; c.line([(x, 8), (x+3.6*cos(a), 8+3.2*sin(a))], 1.8, .1)
        c.poly([(12, 15), (36, 15), (39, 20), (9, 20)], .5); c.line([(8, 3.6), (40, 3.6)], 1.4, .95)
    return F(3, f, 48, 21)
def monitor():
    def f(c, t, i):
        c.poly([(3, 2), (45, 2), (45, 33), (3, 33)], .55, (-.006, -.012)); c.poly([(8, 6), (36, 6), (36, 28), (8, 28)], .05); c.poly([(16, 33), (32, 33), (36, 41), (12, 41)], .3)
        for k in range(3): c.ell(40.4, 10+k*6, 1.9, 1.9, lum=.95 if k == i % 3 else .15)
        s = 1.4*sin(t); c.poly([(12, 11), (19, 13+s), (19, 17), (12, 16)], .98); c.poly([(32, 11), (25, 13+s), (25, 17), (32, 16)], .98)
        c.line([(12, 22), (15, 25), (18, 21.4+s), (22, 25), (25, 21.4-s), (29, 25), (32, 22)], 1.9, .98)
    return bg(f)
# ---------------------------------------------------------------- 6 the seam
def eye():
    def f(c, t, i):
        c.ell(12, 10.5, 10.6, 8.6, lum=.95); k = (8.6, 6.4, 3, 6.4)[i]
        c.ell(12, 10.5, 11.6, 10.2, lum=None, base=.35); c.ell(12, 10.5, 9.6, k*.86, lum=.95); c.ell(9+1.6*sin(t), 10.5, 3.8, min(3.8, k*.8), lum=.5); c.ell(8.6+1.6*sin(t), 10.5, 1.8, min(1.9, k*.6), lum=.05)
    return sm(f)
def shard():
    def f(c, t, i):
        a = t/4; P = lambda r, b: (12+r*cos(a+b), 10.5+r*.9*sin(a+b)); c.poly([P(11, 0), P(5, 1.2), P(10, pi), P(5, -1.2)], .5); c.poly([P(11, 0), P(5, 1.2), P(10, pi), P(0, 0)], .9); c.line([P(9, 0), P(8, pi)], 1.2, .1)
    return sm(f)
def wraith():
    def f(c, t, i):
        for k in range(4): x = 8+k*4.4; c.line([(x, 10), (x+3, 15+1.6*sin(t+k)), (x+5, 20+sin(t+k*2))], 3.4, .3, 1.2)
        c.ell(10, 8.6, 9, 7.6, base=.5); c.ell(6.6, 8.4, 2.3, 2.8, lum=.98); c.ell(12.6, 8.4, 2.3, 2.8, lum=.98); c.ell(6.2, 9, 1.1, 1.4, lum=.05); c.ell(12.2, 9, 1.1, 1.4, lum=.05)
    return sm(f)
def orbit():
    def f(c, t, i):
        c.ell(12, 10.5, 5.4, 5, base=.6)
        for k in range(3): a = t/3+k*2.094; c.ell(12+9.4*cos(a), 10.5+8*sin(a), 2.8, 2.6, base=.5)
    return sm(f)
def seraph():
    def f(c, t, i):
        for k in range(3):
            w = (7+k*3)*sin(t+k*.5); c.poly([(22, 20), (30, 18), (46-k*4, 6+k*3-w*.7), (30-k*3, 8+k*2-w*.5)], (.3, .55, .9)[k]); c.poly([(22, 23), (30, 25), (46-k*4, 37-k*3+w*.7), (30-k*3, 35-k*2+w*.5)], (.3, .55, .9)[k])
        c.ell(20, 21.5, 11, 9.4, base=.5); c.ell(15, 21.5, 5.6, 5.4, lum=.98); c.ell(13.6, 21.5, 3, 3.2, lum=.05); c.poly([(9, 21.5), (0, 18), (4, 21.5), (0, 25)], .9)
    return bg(f)
ALL = [jelly, gull, nautilus, puffer, anemone, cog, bulb, flame, mouse, bomb, stormbird, cloud, fish, mine, squid, plane, blot, pencil, scribble, eraser, floppy, stick, quest, cursor, bug, eye, shard, wraith, orbit]
BIG = [ray, robot, whale, doodle, monitor, seraph]
if __name__ == '__main__':
    P = [(11, c, 1) for c in (13, 14, 8, 10, 4, 8, 7, 2, 12, 5, 14, 15, 5, 12, 10, 15, 12, 7, 12, 10, 14, 5, 7, 14, 13, 4, 14, 14, 7)]
    fr = [f for e in ALL for f in e()]; show(fr, [P[i//4] for i in range(len(fr))], '../build/p_en.png', 6, per=24, bg=(70, 60, 110))
    fr = [f for e in BIG for f in e()]; show(fr, [(11, (14, 8, 6, 15, 12, 10)[i//4], 1) for i in range(len(fr))], '../build/p_bg.png', 6, per=8, bg=(70, 60, 110))
    show(tape(), (0, 12, 1), '../build/p_tape.png', 6, per=3)
