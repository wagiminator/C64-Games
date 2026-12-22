# procedural sprite renderer: supersampled shapes with shading -> 3 tone multicolour
import numpy as np, math
from PIL import Image
S = 4
PAL = [(0,0,0),(255,255,255),(136,57,50),(103,182,189),(139,63,150),(85,160,73),(64,49,141),(191,206,114),
       (139,84,41),(87,66,0),(184,105,98),(80,80,80),(120,120,120),(148,224,137),(120,105,196),(159,159,159)]
class Cv:
    def __init__(s, w=24, h=21):
        s.w, s.h = w, h; s.m = np.zeros((h*S, w*S), bool); s.l = np.zeros((h*S, w*S))
        s.yy, s.xx = np.mgrid[0:h*S, 0:w*S]; s.xx = (s.xx + .5)/S; s.yy = (s.yy + .5)/S
    def put(s, mask, lum):
        s.m |= mask; s.l = np.where(mask, lum, s.l)
    def cut(s, mask): s.m &= ~mask
    def rot(s, cx, cy, a):
        c, n = math.cos(a), math.sin(a); dx, dy = s.xx - cx, s.yy - cy
        return dx*c + dy*n, -dx*n + dy*c
    def ell(s, cx, cy, rx, ry, a=0, lum=None, base=.5, amp=.55, light=(-.45, -.75), cut=False):
        u, v = s.rot(cx, cy, a); u = u/rx; v = v/ry; r2 = u*u + v*v; mask = r2 <= 1
        if cut: s.cut(mask); return mask
        if lum is None:
            nz = np.sqrt(np.clip(1-r2, 0, 1)); c, n = math.cos(a), math.sin(a)
            nx, ny = u*c - v*n, u*n + v*c
            lum = base + amp*(nx*light[0] + ny*light[1] + nz*.35)
        s.put(mask, lum); return mask
    def poly(s, pts, lum=.5, grad=None):
        """grad = (dx, dy): change of brightness per pixel relative to the centre"""
        mask = s.pmask(pts)
        if grad:
            cx = sum(p[0] for p in pts)/len(pts); cy = sum(p[1] for p in pts)/len(pts)
            lum = lum + (s.xx-cx)*grad[0] + (s.yy-cy)*grad[1]
        s.put(mask, lum); return mask
    def pmask(s, pts):
        from PIL import ImageDraw
        im = Image.new('L', (s.w*S, s.h*S)); ImageDraw.Draw(im).polygon([(x*S, y*S) for x, y in pts], fill=1)
        return np.array(im) > 0
    def line(s, pts, w, lum=.5, w2=None):
        """thick polyline, tapering from w to w2"""
        w2 = w if w2 is None else w2; n = len(pts) - 1
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[i+1]; dx, dy = x1-x0, y1-y0; L = dx*dx + dy*dy or 1e-6
            t = np.clip(((s.xx-x0)*dx + (s.yy-y0)*dy)/L, 0, 1)
            d = np.hypot(s.xx-x0-t*dx, s.yy-y0-t*dy); ww = (w + (w2-w)*(i+t)/n)/2
            s.put(d <= ww, lum)
    def ring(s, cx, cy, r0, r1, lum=.5):
        d = np.hypot(s.xx-cx, s.yy-cy); s.put((d <= r1) & (d >= r0), lum)
    def out(s, t1=.33, t2=.80, outline=False, cover=.45, dither=0):
        """-> h x w/2 array: 0 empty, 1 dark ($d025), 2 body, 3 light ($d026)"""
        h, w = s.h, s.w//2
        m = s.m.reshape(h, S, w, 2*S).mean((1, 3)); l = (s.l*s.m).reshape(h, S, w, 2*S).sum((1, 3))
        l = l/np.maximum(1, s.m.reshape(h, S, w, 2*S).sum((1, 3))); on = m >= cover
        if dither:
            yy, xx = np.mgrid[0:h, 0:w]; l = l + dither*(((xx+yy) & 1) - .5)
        r = np.where(l < t1, 1, np.where(l < t2, 2, 3)); r = np.where(on, r, 0)
        if outline:
            p = np.pad(on, 1); inner = p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
            r = np.where(on & ~inner, 1, r)
        return r
def flipx(a): return np.asarray(a)[:, ::-1]
def flipy(a): return np.asarray(a)[::-1]
def hires(a):
    """24x21 bool -> same byte layout as multicolour 21x12"""
    a = np.asarray(a).astype(int); return a[:, 0::2]*2 + a[:, 1::2]
def show(frames, cols, path, scale=6, bg=(30, 30, 60), per=12):
    """preview: frames list of arrays, cols (d025, col, d026) or list of them"""
    H = max(f.shape[0] for f in frames); W = max(f.shape[1] for f in frames)
    n = len(frames); rows = (n+per-1)//per
    im = np.zeros(((H+2)*rows, (W+1)*per, 3), np.uint8); im[:] = bg
    for i, f in enumerate(frames):
        c = cols[i] if isinstance(cols, list) else cols
        y, x = (i//per)*(H+2)+1, (i % per)*(W+1)
        for v in (1, 2, 3):
            ys, xs = np.nonzero(np.asarray(f) == v); im[y+ys, x+xs] = PAL[c[v-1]]
    Image.fromarray(im).resize((im.shape[1]*2*scale//2, im.shape[0]*scale//2), 0).save(path)
