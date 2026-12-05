# -*- coding: utf-8 -*-
"""表情贴脸 v4（2026-12-05，v3 + 近白不贴：白底生成图不再糊出光圈）——按「头顶 + 头部横心」把生成图挪到位，只把头部椭圆贴回立绘。

v1 的错：按「脚底 + 脚心」对齐整图，人像比例一变，头就飘几十像素，贴上去是一块错位的头发。
v2 的错：用 paste(mask=L) 贴，L 掩膜只按灰度混 RGB，把生成图的黑底也糊上去了。
v3：源图 alpha 与椭圆权重相乘后整体 alpha_composite；椭圆内再加一道「近黑不贴」，
生成图是不透明黑底也不会带进来。剪影百分之百沿用立绘，所以渲染侧护栏永远放行。

用法：python 表情贴脸.py --base <立绘> --in <生成图> --out <输出> [--feather 12] [--black 56] [--grow 1.0]
"""
import argparse, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops


def mask(img, th=128):
    return np.asarray(img.convert('RGBA'))[:, :, 3] >= th


def bbox(m):
    ys, xs = np.where(m)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def head_band(m, frac=0.22):
    """头顶往下 frac 这一段：横心、左右宽、顶 y。"""
    x0, y0, x1, y1 = bbox(m)
    h = y1 - y0 + 1
    band = m[y0:y0 + max(4, int(h * frac)), :]
    xs = np.where(band)[1]
    return float(xs.mean()), (xs.max() - xs.min() + 1), y0, h


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', required=True)
    ap.add_argument('--in', dest='inp', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--feather', type=int, default=12)
    ap.add_argument('--black', type=int, default=56)
    ap.add_argument('--grow', type=float, default=1.0)
    a = ap.parse_args()

    base = Image.open(a.base).convert('RGBA')
    bw, bh = base.size
    bm = mask(base)
    bcx, bwid, btop, bH = head_band(bm)

    gen = Image.open(a.inp).convert('RGBA')
    gm = mask(gen)
    gcx, gwid, gtop, gH = head_band(gm)

    # 先按「头宽」等比缩放（五官大小才对得上），再平移到头顶与横心重合
    k = (bwid * a.grow) / float(gwid)
    gen2 = gen.resize((max(1, int(round(gen.width * k))), max(1, int(round(gen.height * k)))), Image.LANCZOS)
    gm2 = mask(gen2)
    g2cx, g2wid, g2top, g2H = head_band(gm2)
    dx = int(round(bcx - g2cx))
    dy = int(round(btop - g2top))

    laid = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    laid.alpha_composite(gen2, (dx, dy))

    # 生成图常是不透明黑底：椭圆内「近黑」的像素不贴，免得头顶糊一块黑
    arr = np.asarray(laid).copy()
    rgb = arr[:, :, :3].astype(np.int16)
    not_black = rgb.max(axis=2) > a.black
    # 2026-12-05：生成图若是白底（这次青衫少女出图是白底），椭圆里会把白底糊成一圈白光。
    # 近白且低饱和（三通道都 ≥238 且彼此差 ≤8）的像素不贴；皮肤高光通常带色偏，不会被挖掉。
    not_white = ~((rgb.min(axis=2) >= 238) & ((rgb.max(axis=2) - rgb.min(axis=2)) <= 8))
    inner = Image.fromarray(np.where(not_black & not_white, 255, 0).astype(np.uint8), 'L')
    laid.putalpha(ImageChops.multiply(laid.getchannel('A'), inner))

    # 椭圆：横 rx 取头宽 44%，纵 ry 取头宽 40%（眉到嘴都盖住），中心在头顶下 0.55 个头宽
    rx = int(bwid * 0.44)
    ry = int(bwid * 0.40)
    cy = btop + int(bwid * 0.52)
    m = Image.new('L', (bw, bh), 0)
    ImageDraw.Draw(m).ellipse((bcx - rx, cy - ry, bcx + rx, cy + ry), fill=255)
    if a.feather:
        m = m.filter(ImageFilter.GaussianBlur(a.feather / 3.0))

    # 关键：不能 paste(laid, mask=m)——L 掩膜只按灰度混 RGB，会把透明区的黑色底也贴上去。
    # 先把「椭圆权重」乘进源图自己的 alpha，再整体 alpha_composite。
    laid.putalpha(ImageChops.multiply(laid.getchannel('A'), m))
    out = Image.alpha_composite(base, laid)
    out.save(a.out)
    print('FACE|%s|头宽 %d 顶 %d｜椭圆 cx=%.1f cy=%d rx=%d ry=%d｜画布 %dx%d'
          % (os.path.basename(a.out), bwid, btop, bcx, cy, rx, ry, bw, bh))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
