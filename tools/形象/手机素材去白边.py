# -*- coding: utf-8 -*-
"""手机素材去白边 v2：颜色向透明区渗展（bleed）+ 轮廓亮像素改写成内侧真实色。
用法：python 手机素材去白边.py [--apply]
"""
import sys, os, glob
import numpy as np
from PIL import Image

APK = r'F:\Daodao\src\_apk\assets'
PREF = ('stand_', 'walk8_', 'wave_', 'ride_', 'expr_', '_walk6_', 'peek', 'mount_')


def targets():
    out = []
    for p in glob.glob(os.path.join(APK, '*.png')):
        if os.path.basename(p).startswith(PREF):
            out.append(p)
    return out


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


def clean(path, apply):
    im = Image.open(path).convert('RGBA')
    a = np.array(im)
    rgb = a[:, :, :3].astype(np.float32)
    alpha = a[:, :, 3].astype(np.float32)
    L = rgb.mean(axis=2)
    sat = rgb.max(axis=2) - rgb.min(axis=2)

    col = bleed(rgb, alpha)
    # 轮廓带：alpha 在 [8,250] 且靠近透明
    t = (alpha < 8).astype(np.float32)
    from PIL import ImageFilter
    near = np.array(Image.fromarray((t * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))) > 0
    ring = near & (alpha >= 8)
    bright = ring & (L >= 168) & (sat <= 50)

    before = (L[ring].mean(), np.percentile(L[ring], 90)) if ring.any() else (0, 0)
    rgb[bright] = col[bright]
    # 透明/近透明区一律用渗展色，避免滤波取到白
    low = alpha < 24
    rgb[low] = col[low]
    out = np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), a[:, :, 3]])
    img = Image.fromarray(out, 'RGBA')
    after = (rgb[ring].mean(), np.percentile(rgb[ring], 90)) if ring.any() else (0, 0)
    if apply:
        img.save(path)
    return before, after, int(bright.sum())


if __name__ == '__main__':
    apply = '--apply' in sys.argv
    files = targets()
    tot = 0; imp = 0
    worse = []
    for p in files:
        b, af, n = clean(p, apply)
        tot += 1
        if af[0] + 1 < b[0]:
            imp += 1
        elif af[0] > b[0] + 1:
            worse.append((os.path.basename(p), round(b[0], 1), round(af[0], 1)))
    print('sprites=%d improved=%d worse=%d apply=%s' % (tot, imp, len(worse), apply))
    for w in worse[:6]:
        print('  worse', w)
