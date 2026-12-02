# -*- coding: utf-8 -*-
"""单张试验：颜色去污染（ring 一律换成渗展内侧色），不改 alpha。"""
import numpy as np
from PIL import Image, ImageFilter
import sys

def bleed(rgb, alpha, iters=8):
    known = alpha >= 240
    col = rgb.astype(np.float32).copy()
    for _ in range(iters):
        acc = np.zeros_like(col); cnt = np.zeros(alpha.shape, np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k = np.roll(known, (dy, dx), (0, 1)); c = np.roll(col, (dy, dx), (0, 1))
            acc += c * k[..., None]; cnt += k
        new = (~known) & (cnt > 0)
        col[new] = acc[new] / cnt[new][:, None]
        known = known | new
    return col

def process(src, dst, r=4):
    im = Image.open(src).convert('RGBA')
    a = np.array(im); rgb = a[:, :, :3].astype(np.float32); al = a[:, :, 3].astype(np.float32)
    col = bleed(rgb, al)
    t = (al < 8).astype(np.uint8) * 255
    near = np.array(Image.fromarray(t).filter(ImageFilter.MaxFilter(r * 2 + 1))) > 0
    ring = near & (al >= 8) & (al < 252)
    rgb[ring] = col[ring]
    out = np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), a[:, :, 3]])
    Image.fromarray(out, 'RGBA').save(dst)
    L0 = a[:, :, :3].astype(np.float32).mean(axis=2)[ring].mean()
    L1 = rgb.mean(axis=2)[ring].mean()
    print('ring L %.1f -> %.1f  (n=%d)' % (L0, L1, ring.sum()))

if __name__ == '__main__':
    process(sys.argv[1], sys.argv[2])
