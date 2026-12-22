# pictures: multicolour bitmaps and character bosses
import numpy as np, itertools, sys, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ART = ROOT + '/tools/art/src/'
PAL = np.array([(0,0,0),(255,255,255),(129,51,56),(117,206,200),(142,60,151),(86,172,77),(46,44,155),(237,241,113),
                (142,80,41),(85,56,0),(196,108,113),(74,74,74),(123,123,123),(169,255,159),(112,108,215),(178,178,178)], float)/255
BAY = np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.0 - .5
def koala(name, rows=25, strength=.09, bg=0, shift=0, gamma=1.0):
    im = Image.open(ART+name+'.png').convert('RGB'); w, h = im.size; ar = 40/rows
    tw = min(w, int(h*ar)); th = int(tw/ar); x = (w-tw)//2; y = min(h-th, max(0, (h-th)//2 + int(shift*h)))
    im = im.crop((x, y, x+tw, y+th)).resize((320, rows*8), Image.LANCZOS).resize((160, rows*8), Image.BOX)
    a = np.clip(np.asarray(im).astype(float)/255, 0, 1)**(1/gamma)
    bm = bytearray(8000); sc = bytearray(1000); co = bytearray(1000); pix = np.zeros((200, 160), int)
    off = BAY[np.arange(8)[:, None] % 4, (np.arange(4)[None]*2) % 4][..., None]*strength*2; prev = None
    for cy in range(rows):
        for cx in range(40):
            v = a[cy*8:cy*8+8, cx*4:cx*4+4] + off
            d = ((v[:, :, None] - PAL)**2).sum(-1); hist = np.bincount(d.argmin(-1).ravel(), minlength=16)
            pool = [c for c in np.argsort(-hist, kind='stable') if c != bg][:6]; best = None
            for trio in itertools.combinations(pool, 3):
                e = d[:, :, [bg, *trio]].min(-1).sum()
                if best is None or e < best[0]: best = (e, trio)
            trio = [int(c) for c in best[1]]
            if prev:       # keep the slots of the left neighbour: compresses better
                trio = min(itertools.permutations(trio), key=lambda t: sum(x != y for x, y in zip(t, prev)))
            cols = [bg, *trio]; idx = d[:, :, cols].argmin(-1)
            used = set(idx.ravel())
            if prev: trio = [t if k+1 in used else prev[k] for k, t in enumerate(trio)]
            prev = trio; o = cy*40+cx
            pix[cy*8:cy*8+8, cx*4:cx*4+4] = np.array(cols)[idx]
            sc[o] = trio[0] << 4 | trio[1]; co[o] = trio[2]
            for y in range(8): bm[o*8+y] = int(idx[y, 0])<<6 | int(idx[y, 1])<<4 | int(idx[y, 2])<<2 | int(idx[y, 3])
    Image.fromarray((PAL[pix]*255).astype(np.uint8)).resize((640, 400), 0).save(ROOT+'/build/pic_%s.png' % name)
    return bytes(bm) + bytes(sc) + bytes(co) + bytes([bg])

def load(name): return np.asarray(Image.open(ART+name+'.png').convert('RGB')).astype(float)/255
def bbox(a, thr=.13, white=False):
    m = (a.max(-1) > thr) if not white else (a.min(-1) < .87)
    ys, xs = np.nonzero(m); return [int(np.percentile(xs, .3)), int(np.percentile(ys, .3)), int(np.percentile(xs, 99.7))+1, int(np.percentile(ys, 99.7))+1]
def quant(a, box, w, h, cols, thr=.13, white=False, cover=.45, dith=.05, fill=False, lights=None):
    """picture region -> h*8 x w*4 array 0..3; cols = colour index for 1 (d022), 2 (d023), 3 (d800)"""
    im = Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)).crop(box); W, H = w*4, h*8
    b = np.asarray(im.resize((W*4, H*4), Image.LANCZOS)).astype(float)/255
    m = (b.max(-1) > thr) if not white else (b.min(-1) < .87)
    if fill:
        from scipy import ndimage
        m = ndimage.binary_closing(np.pad(m, 8), iterations=6)[8:-8, 8:-8] | m; m = ndimage.binary_fill_holes(m)
    M = m.reshape(H, 4, W, 4).mean((1, 3)); c = (b*m[..., None]).reshape(H, 4, W, 4, 3).sum((1, 3))/np.maximum(1, m.reshape(H, 4, W, 4).sum((1, 3)))[..., None]
    lum = c @ np.array([.3, .59, .11])
    # brightness mapping: the three colours sorted by luminance, thresholds from the picture itself
    pl = PAL[list(cols)] @ np.array([.3, .59, .11]); order = np.argsort(pl)
    on = M >= cover; q = lights or (np.percentile(lum[on], 38), np.percentile(lum[on], 80))
    yy, xx = np.mgrid[0:H, 0:W]; l = lum + dith*(((xx+yy) & 1)-.5)
    k = (l > q[0]).astype(int) + (l > q[1]).astype(int); return np.where(on, order[k]+1, 0)
def chars(a):
    h, w = a.shape[0]//8, a.shape[1]//4
    return [[bytes(int(a[r*8+y, c*4])<<6 | int(a[r*8+y, c*4+1])<<4 | int(a[r*8+y, c*4+2])<<2 | int(a[r*8+y, c*4+3]) for y in range(8)) for c in range(w)] for r in range(h)]
def boss(L, S, maxn=207, minpx=7):
    """two arrays -> map (h x w codes from 48, 0 blank), chars light, chars shadow. Rare small tiles are merged"""
    cl, cs = chars(L), chars(S); h, w = len(cl), len(cl[0]); cells = {}
    blank = bytes(8)
    for r in range(h):
        for c in range(w):
            k = (cl[r][c], cs[r][c])
            nz = sum(bin(x).count('1') for x in k[0]+k[1])
            if nz < minpx: k = (blank, blank)
            cells[r, c] = k
    uniq = {}
    for k in cells.values(): uniq[k] = uniq.get(k, 0)+1
    uniq.pop((blank, blank), None)
    keys = list(uniq)
    def px(k): return np.array([[b >> s & 3 for s in (6, 4, 2, 0)] for x in k for b in x])
    P = {k: px(k) for k in keys}; rep = {}
    n0 = len(keys)
    if len(keys) > maxn:
        A = np.array([P[k] for k in keys]); n = len(keys)
        D = np.array([(A != A[i]).sum((1, 2)) for i in range(n)]).astype(float); np.fill_diagonal(D, 999)
        alive = set(range(n)); to = {}
        while len(alive) > maxn:
            i, j = np.unravel_index(D.argmin(), D.shape)
            D[j, :] = 999; D[:, j] = 999; alive.discard(j); to[j] = i
        for j in to:
            i = to[j]
            while i in to: i = to[i]
            rep[keys[j]] = keys[i]
        keys = [keys[i] for i in sorted(alive)]
    code = {k: 48+i for i, k in enumerate(keys)}; code[(blank, blank)] = 0
    m = np.array([[code[rep.get(cells[r, c], cells[r, c])] for c in range(w)] for r in range(h)])
    return m, [k[0] for k in keys], [k[1] for k in keys], n0
def preview(m, cl, cs, colsL, colsS, bg, path):
    out = []
    for ch, cols, b in ((cl, colsL, bg[0]), (cs, colsS, bg[1])):
        h, w = m.shape; im = np.zeros((h*8, w*4), int)
        for r in range(h):
            for c in range(w):
                if m[r, c]:
                    t = ch[m[r, c]-48]
                    for y in range(8):
                        for x in range(4): im[r*8+y, c*4+x] = t[y] >> (6-2*x) & 3
        out.append(PAL[np.array([b, *cols])[im]])
    a = np.concatenate([out[0], np.zeros((out[0].shape[0], 6, 3)), out[1]], 1)
    Image.fromarray((a*255).astype(np.uint8)).resize((a.shape[1]*6, a.shape[0]*3), 0).save(path)
# w, h, colours light / shadow (d022, d023, d800), background, options
BOSS = {1: (20, 14, (9, 8, 7), (6, 14, 3), (4, 0), {}, {}),
        2: (16, 16, (9, 8, 7), (2, 8, 7), (0, 0), dict(fill=True), dict(fill=True)),
        3: (18, 15, (6, 14, 3), (11, 12, 1), (0, 6), dict(fill=True), dict(fill=True)),
        4: (22, 13, (11, 15, 0), (11, 15, 1), (1, 0), dict(white=True, fill=True), dict(fill=True, thr=.22)),
        5: (16, 16, (0, 14, 1), (11, 13, 5), (6, 0), dict(fill=True), dict(fill=True, thr=.2)),
        6: (16, 15, (11, 1, 4), (9, 8, 7), (0, 0), dict(fill=True), dict(fill=True))}
def get_boss(n, prev=False):
    w, h, cl, cs, bg, ol, os_ = BOSS[n]; q = []
    for suf, cols, o in (('', cl, ol), ('s', cs, os_)):
        a = load('boss%d%s' % (n, suf)); o = dict(o)
        q.append(quant(a, bbox(a, o.get('thr', .13), o.get('white', False)), w, h, cols, **o))
    m, c0, c1, n0 = boss(*q)
    if prev: preview(m, c0, c1, cl, cs, bg, ROOT+'/build/boss%d.png' % n); print(n, 'tiles', n0, '->', len(c0))
    return m, c0, c1, cl, cs
if __name__ == '__main__':
    if len(sys.argv) > 1:
        for n in range(1, 7):
            if os.path.exists(ART+'boss%ds.png' % n): get_boss(n, True)
    else:
        for n in ('title', 'st1', 'st2', 'st3', 'st4', 'st5', 'st6', 'end'): koala(n, 25 if n == 'title' else 20)
