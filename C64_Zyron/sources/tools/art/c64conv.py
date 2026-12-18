# Convert generated pixel-art images into C64 multicolour sprite data.
# Classes: 0 transparent, 1 = $d025 (dark grey), 2 = sprite colour, 3 = $d026 (white)
from PIL import Image
import numpy as np

def load_classes(path, body_rgb, bg_thresh=38):
    """Per source pixel: 0 background, 1 dark, 2 body, 3 white (nearest of the prompt palette)."""
    im = np.asarray(Image.open(path).convert('RGB')).astype(np.int32)
    pal = np.array([(0x50, 0x50, 0x50), body_rgb, (0xff, 0xff, 0xff)], dtype=np.int32)
    d = ((im[:, :, None, :] - pal[None, None, :, :]) ** 2).sum(-1)
    cls = d.argmin(-1) + 1
    bg = im.max(-1) < bg_thresh
    cls[bg] = 0
    return cls

def bbox(cls):
    ys, xs = np.nonzero(cls)
    # ignore sparse outliers: use 0.2 / 99.8 percentiles
    return (int(np.percentile(xs, 0.2)), int(np.percentile(ys, 0.2)),
            int(np.percentile(xs, 99.8)) + 1, int(np.percentile(ys, 99.8)) + 1)

def to_fat(cls, box_fat, fit='contain', cover=0.42, flip=False):
    """Fit the object into box_fat = (x0, y0, w, h) in fat pixels (1 fat px = 2x1 square px).
    Returns a 2D list (h rows of w classes) placed later by the caller."""
    x0, y0, x1, y1 = bbox(cls)
    src = cls[y0:y1, x0:x1]
    if flip: src = src[:, ::-1]
    bw, bh = src.shape[1], src.shape[0]
    _, _, W, H = box_fat
    sx = (W * 2) / bw; sy = H / bh
    s = min(sx, sy) if fit == 'contain' else max(sx, sy)
    tw = max(1, round(bw * s / 2)); th = max(1, round(bh * s))
    out = np.zeros((th, tw), dtype=np.int32)
    for ty in range(th):
        ya, yb = int(ty * bh / th), max(int(ty * bh / th) + 1, int((ty + 1) * bh / th))
        for tx in range(tw):
            xa, xb = int(tx * bw / tw), max(int(tx * bw / tw) + 1, int((tx + 1) * bw / tw))
            cell = src[ya:yb, xa:xb].ravel()
            n = cell.size
            cnt = np.bincount(cell, minlength=4)
            if cnt[1:].sum() < cover * n: continue
            # thin white / body details survive: weight them a bit
            w = cnt[1:] * np.array([1.0, 1.0, 1.35])
            out[ty, tx] = int(w.argmax()) + 1
    return out

def place(spr_p, arr, box_fat, valign='center', halign='center'):
    x0, y0, W, H = box_fat
    th, tw = arr.shape
    ox = x0 + ((W - tw) // 2 if halign == 'center' else (0 if halign == 'left' else W - tw))
    oy = y0 + ((H - th) // 2 if valign == 'center' else (0 if valign == 'top' else H - th))
    for y in range(th):
        for x in range(tw):
            if arr[y, x] and 0 <= oy + y < len(spr_p) and 0 <= ox + x < len(spr_p[0]):
                spr_p[oy + y][ox + x] = int(arr[y, x])
    return spr_p

PAL = [(0,0,0),(255,255,255),(136,57,50),(103,182,189),(139,63,150),(85,160,73),(64,49,141),(191,206,114),
       (139,84,41),(87,66,0),(184,105,98),(80,80,80),(120,120,120),(148,224,137),(120,105,196),(159,159,159)]

def preview(sprites, path, cols=8, scale=4, bg=(20, 20, 32)):
    """sprites: list of (pixels 2D list, colour index)"""
    n = len(sprites)
    rows = (n + cols - 1) // cols
    cw = max(len(p[0]) for p, c in sprites) * 2 * scale + 8
    ch = max(len(p) for p, c in sprites) * scale + 8
    im = Image.new('RGB', (cols * cw, rows * ch), bg)
    px = im.load()
    for i, (p, c) in enumerate(sprites):
        ox = (i % cols) * cw + 4; oy = (i // cols) * ch + 4
        for y, row in enumerate(p):
            for x, v in enumerate(row):
                if v:
                    col = [None, PAL[11], PAL[c], PAL[1]][v]
                    for k in range(2 * scale):
                        for j in range(scale):
                            px[ox + x * 2 * scale + k, oy + y * scale + j] = col
    im.save(path)
