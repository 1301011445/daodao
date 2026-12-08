# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-08 | 按「评审表 A1」自己的口径缩头，直到评审真测到 6.5 以上
"""A1 头身比对齐（评审口径闭环）

背景：头身修正.py 用「自上而下第一条窄于 0.55 头宽」定脖子，评审表 A1 用「8%–30% 区间
宽度局部最小值 + 下陷≥0.30」定脖子，两把尺子对同一张图差 1 个头身（face_0：7.08 vs 6.06）。
出片要过的是评审，所以这里直接拿评审的 head_ratio 当前馈，缩头迭代到评审测出 ≥6.8。

只动头顶→脖子这一段，脖子以下一像素不动；接缝 6 行交叉淡化。
用法：
  python A1评审口径缩头.py --dry     # 只写 _new_review，不动线上
  python A1评审口径缩头.py --apply   # 备份 .bak_<stamp>_a1rv 后替换
"""
import glob
import importlib.util
import os
import shutil
import sys

import numpy as np
from PIL import Image

TOOLS = os.path.dirname(os.path.abspath(__file__))
BUN = r"F:\Daodao\src\桌面分身\_bundle"
OUT = os.path.join(BUN, "_new_review")
TARGET = 6.9
STAMP = sys.argv[-1] if sys.argv[-1].startswith('2') else '20261208_a1rv'


def load_review():
    spec = importlib.util.spec_from_file_location('rev', os.path.join(TOOLS, '评审表A1_A10.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build(im, neck, k):
    """把头顶到脖子这一段纵向缩 k 倍（k<1），脖子行保持不动。"""
    W, H = im.size
    hH = max(8, int(round(neck * k)))
    head = im.crop((0, 0, W, neck)).resize((W, hH), Image.LANCZOS)
    body = im.crop((0, neck, W, H))
    out = Image.new('RGBA', (W, hH + body.height), (0, 0, 0, 0))
    out.alpha_composite(head, (0, 0))
    out.alpha_composite(body, (0, hH))
    a = np.asarray(out).astype(np.float32)
    top = a[hH - 1].copy()
    bot = a[hH].copy()
    for d in range(-3, 4):
        y = hH + d
        if 0 <= y < out.height:
            t = (d + 3) / 6.0
            a[y] = top * (1 - t) + bot * t
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def main():
    rev = load_review()
    apply = '--apply' in sys.argv
    pad_only = '--pad' in sys.argv
    files = [p for p in sorted(glob.glob(os.path.join(BUN, 'face_*.png')))
             if '.bak' not in os.path.basename(p)]
    os.makedirs(OUT, exist_ok=True)
    if pad_only:
        # 缩头时裁到了轮廓框，四边透明留白没了 → A6 报「素材触边」。这里补 8 px 透明边。
        fixed = 0
        for p in files:
            im = Image.open(p).convert('RGBA')
            m = np.asarray(im)[:, :, 3] > 8
            touch = m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any()
            if not touch:
                continue
            m2 = rev.char_mask(np.asarray(im))
            r, H, neck = rev.head_ratio(m2)
            rv = r if r is not None else 0.0
            if rv and not (6.5 <= rv <= 8.0):
                continue
            out = Image.new('RGBA', (im.width + 16, im.height + 16), (0, 0, 0, 0))
            out.alpha_composite(im, (8, 8))
            bak = p + '.bak_' + STAMP + '_pad'
            if not os.path.exists(bak):
                shutil.copy2(p, bak)
            out.save(p)
            print('%s 补 8px 透明边（评审 %.2f）' % (os.path.basename(p), rv))
            fixed += 1
        print('A1PAD|fixed=%d' % fixed)
        return
    fixed = 0
    for p in files:
        n = os.path.basename(p)
        arr = rev.rgba(p)
        im = Image.fromarray(arr.astype(np.uint8)) if isinstance(arr, np.ndarray) else arr
        m = rev.char_mask(arr)
        r, H, neck = rev.head_ratio(m)
        if r is None or neck is None:
            print('%s 评审测不出颈（NA），跳过' % n)
            continue
        if 6.5 <= r <= 8.0:
            print('%s 评审 %.2f 已达标，跳过' % (n, r))
            continue
        # 裁剪到轮廓框内做，避免留白影响行号
        x0, y0, x1, y1 = rev.bbox(m)
        crop = im.crop((x0, y0, x1 + 1, y1 + 1))
        k = 1.0
        best, best_r = None, r
        for _ in range(5):
            trial = build(crop, neck, k)
            m2 = rev.char_mask(np.asarray(trial))
            r2, H2, neck2 = rev.head_ratio(m2)
            if r2 is None:
                break
            best, best_r = trial, r2
            if abs(r2 - TARGET) <= 0.15:
                break
            k *= (r2 / TARGET) ** 0.9
            k = max(0.70, min(1.0, k))
            if k <= 0.70:
                break
        if best is None:
            print('%s 缩头后评审测不出颈，跳过' % n)
            continue
        out = os.path.join(OUT, n)
        best.save(out)
        print('%s 评审 %.2f → %.2f（k=%.3f，尺寸 %dx%d → %dx%d）' %
              (n, r, best_r, k, crop.size[0], crop.size[1], best.size[0], best.size[1]))
        if apply:
            bak = os.path.join(BUN, n + '.bak_' + STAMP)
            if not os.path.exists(bak):
                shutil.copy2(p, bak)
            shutil.copy2(out, p)
        fixed += 1
    print('A1RV|apply=%d|fixed=%d' % (int(apply), fixed))


if __name__ == '__main__':
    main()

