# Convert a picture into a C64 multicolour bitmap (Koala layout) with ordered dithering.
import sys
import numpy as np
from PIL import Image

# colodore-like palette
PAL = np.array([(0,0,0),(255,255,255),(129,51,56),(117,206,200),(142,60,151),(86,172,77),(46,44,155),(237,241,113),
                (142,80,41),(85,56,0),(196,108,113),(74,74,74),(123,123,123),(169,255,159),(112,108,215),(178,178,178)], float)

def lin(c): return (c / 255.0) ** 2.2

def convert(path, bg=0, strength=0.09, crop=None, gamma_boost=1.0, anchor=0.5):
    im = Image.open(path).convert('RGB')
    w, h = im.size
    if crop is None:                       # crop to 16:10 (anchor 0 = top, 0.5 = centre, 1 = bottom)
        tw = min(w, int(h * 1.6)); th = int(tw / 1.6)
        y0 = int((h - th) * anchor)
        crop = ((w - tw) // 2, y0, (w - tw) // 2 + tw, y0 + th)
    im = im.crop(crop).resize((320, 200), Image.LANCZOS).resize((160, 200), Image.BOX)
    a = np.asarray(im).astype(float) / 255.0
    a = np.clip(a ** (1 / gamma_boost), 0, 1)
    P = PAL / 255.0
    bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 - 0.5
    pix = np.zeros((200, 160), int)
    bitmap = bytearray(8000); screen = bytearray(1000); color = bytearray(1000)
    for cy in range(25):
        for cx in range(40):
            blk = a[cy * 8:cy * 8 + 8, cx * 4:cx * 4 + 4]           # 8 x 4 x 3
            off = bayer[np.arange(8)[:, None] % 4, (np.arange(4)[None, :] * 2) % 4][..., None] * strength * 2
            v = blk + off
            d = ((v[:, :, None, :] - P[None, None, :, :]) ** 2).sum(-1)
            near = d.argmin(-1)
            # choose 3 colours besides the background: greedy on squared error
            cand = [c for c in range(16) if c != bg]
            best = None
            hist = np.bincount(near.ravel(), minlength=16)
            pool = [c for c in np.argsort(-hist) if c != bg][:6]
            import itertools
            for trio in itertools.combinations(pool, 3) if len(pool) >= 3 else [tuple(pool) + (pool[0],) * (3 - len(pool))]:
                cols = [bg] + list(trio)
                dd = ((v[:, :, None, :] - P[cols][None, None, :, :]) ** 2).sum(-1)
                err = dd.min(-1).sum()
                if best is None or err < best[0]: best = (err, cols, dd.argmin(-1))
            _, cols, idx = best
            pix[cy * 8:cy * 8 + 8, cx * 4:cx * 4 + 4] = np.array(cols)[idx]
            screen[cy * 40 + cx] = (cols[1] << 4) | cols[2]
            color[cy * 40 + cx] = cols[3]
            for y in range(8):
                b = 0
                for x in range(4): b = (b << 2) | int(idx[y, x])
                bitmap[(cy * 40 + cx) * 8 + y] = b
    return bitmap, screen, color, bg, pix

def render(pix, path):
    rgb = PAL[pix].astype(np.uint8)
    Image.fromarray(rgb).resize((320 * 2, 200 * 2), Image.NEAREST).save(path)

if __name__ == '__main__':
    src, out = sys.argv[1], sys.argv[2]
    bm, sc, co, bg, pix = convert(src, anchor=float(sys.argv[3]) if len(sys.argv) > 3 else 0.5)
    kla = bytes([0x00, 0x60]) + bytes(bm) + bytes(sc) + bytes(co) + bytes([bg])
    open(out + '.kla', 'wb').write(kla)
    # for tools/package.py: screen, 24 bytes pad, colours, background colour; bitmap
    seg1 = bytes(sc) + bytes(24) + bytes(co) + bytes([bg])
    open(out + '_scr.bin', 'wb').write(seg1)
    open(out + '_bmp.bin', 'wb').write(bytes(bm))
    render(pix, out + '_preview.png')
    print('ok', len(kla), len(seg1))
