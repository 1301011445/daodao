# -*- coding: utf-8 -*-
"""表情归一 v2（2026-12-04）——按「立绘画布 + 轮廓高度 + 脚底 + 脚心」把表情整图贴回去。

为什么 v1 不够：v1 只按高度缩放、按整框水平居中。剑客的立绘 bbox 里含佩剑，整框中心比身体中心
偏右几十像素，按整框居中会把人整体往左推。改成三锚点：高度对齐、脚底对齐、**脚心**（最底下 8%
那条的水平中心）对齐，人就不会在换表情时跳。

用法：
  python 表情归一_v2.py --base <立绘> --in <表情> --out <输出> [--alpha 128] [--report]
输出一行 NORM|...
"""
import argparse, os
import numpy as np
from PIL import Image


def mask(img, th):
    a = np.asarray(img.convert('RGBA'))[:, :, 3] >= th
    return a


def bbox(m):
    ys, xs = np.where(m)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def feet_center(m, frac=0.08):
    x0, y0, x1, y1 = bbox(m)
    h = y1 - y0 + 1
    band = m[max(y0, y1 - max(2, int(h * frac))):y1 + 1, :]
    xs = np.where(band)[1]
    return float(xs.mean()) if xs.size else (x0 + x1) / 2.0


def norm(base_path, in_path, out_path, alpha=128, verbose=True):
    base = Image.open(base_path).convert('RGBA')
    bw, bh = base.size
    bm = mask(base, alpha)
    bx0, by0, bx1, by1 = bbox(bm)
    bH = by1 - by0 + 1
    bfeet = feet_center(bm)

    src = Image.open(in_path).convert('RGBA')
    sm = mask(src, alpha)
    sx0, sy0, sx1, sy1 = bbox(sm)
    crop = src.crop((sx0, sy0, sx1 + 1, sy1 + 1))
    sH = sy1 - sy0 + 1
    k = bH / float(sH)
    crop = crop.resize((max(1, int(round(crop.width * k))), bH), Image.LANCZOS)

    # 缩放后重算脚心（像素级），再定水平位置
    cm = np.asarray(crop)[:, :, 3] >= alpha
    cfeet = feet_center(cm)
    x = int(round(bfeet - cfeet))
    y = by1 - bH + 1

    out = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    out.alpha_composite(crop, (x, y))
    out.save(out_path)

    om = mask(out, alpha)
    ox0, oy0, ox1, oy1 = bbox(om)
    oH, oW = oy1 - oy0 + 1, ox1 - ox0 + 1
    bW = bx1 - bx0 + 1
    dW = abs(oW - bW) / float(bW) * 100
    dH = abs(oH - bH) / float(bH) * 100
    dFeet = feet_center(om) - bfeet
    dBottom = oy1 - by1
    ok = (dH <= 6 and dW <= 15 and abs(dFeet) <= 2 and abs(dBottom) <= 1)
    if verbose:
        print('NORM|%s->%s|%dx%d|轮廓 %dx%d（立绘 %dx%d）|高差%.1f%% 宽差%.1f%% 脚心%+.1fpx 底%+dpx|%s'
              % (os.path.basename(in_path), os.path.basename(out_path), bw, bh,
                 oW, oH, bW, bH, dH, dW, dFeet, dBottom, 'PASS' if ok else 'FAIL'))
    return ok, dict(dH=dH, dW=dW, dFeet=dFeet, dBottom=dBottom)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', required=True)
    ap.add_argument('--in', dest='inp', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--alpha', type=int, default=128)
    a = ap.parse_args()
    ok, _ = norm(a.base, a.inp, a.out, a.alpha)
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
