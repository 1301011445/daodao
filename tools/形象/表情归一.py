# -*- coding: utf-8 -*-
# 程序版本：v0.1 | 2026-12-01 | Q-197 表情整图归一：按立绘基准裁到同高、同画幅，输出可直接换的差值图
"""表情归一.py

为什么要它：8/9 号的表情整图与立绘不是同一版画（画布/构图/姿势不同），换上去人会跳，
pet.cs 只能在轮廓差 >15%/6% 时拦掉。真正解法不是拦，而是把新画的表情按「立绘画幅+
轮廓高度」归一：裁到内容框、按高度缩放、水平居中贴回同尺寸画布，产出与立绘同基准的图。

用法：
  python 表情归一.py --base <立绘png> --in <表情png> --out <输出png>
输出：立绘与输出的画布、轮廓（宽x高）、宽高差百分比；差 >15%/6% 时提示仍会被护栏拦。
"""
import argparse, os
from PIL import Image


def bbox(img, alpha_min=10):
    a = img.split()[-1] if img.mode == 'RGBA' else None
    if a is None:
        img = img.convert('RGBA')
        a = img.split()[-1]
    return a.point(lambda v: 255 if v > alpha_min else 0).getbbox()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', required=True)
    ap.add_argument('--in', dest='inp', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()

    base = Image.open(a.base).convert('RGBA')
    bw, bh = base.size
    bb = bbox(base)
    bbox_h = bb[3] - bb[1]
    bbox_w = bb[2] - bb[0]

    src = Image.open(a.inp).convert('RGBA')
    sb = bbox(src)
    crop = src.crop(sb)
    scale = bbox_h / float(crop.size[1])
    crop = crop.resize((max(1, int(round(crop.size[0] * scale))), bbox_h), Image.LANCZOS)

    out = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    x = int(round((bw - crop.size[0]) / 2.0))
    y = bb[1]
    out.alpha_composite(crop, (max(0, x), max(0, y)))
    out.save(a.out)

    ob = bbox(out)
    ow, oh = ob[2] - ob[0], ob[3] - ob[1]
    dw = abs(ow - bbox_w) / float(bbox_w) * 100
    dh = abs(oh - bbox_h) / float(bbox_h) * 100
    print('NORM base %dx%d 轮廓 %dx%d | out %dx%d 轮廓 %dx%d | 宽差 %.1f%% 高差 %.1f%% → %s'
          % (bw, bh, bbox_w, bbox_h, bw, bh, ow, oh, dw, dh,
             'PASS(护栏会放行)' if (dw <= 15 and dh <= 6) else 'FAIL(仍会被护栏拦)'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
