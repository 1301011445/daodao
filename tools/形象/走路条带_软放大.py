# -*- coding: utf-8 -*-
"""走路条带「软放大」v1（2026-12-08）
不再整块切腿（那样会留下硬接缝/矩形缺口），改成对整张图做下半身平滑形变：
从胯线往下按 t^1.5 的权重，把下半身横向放大 + 左右摆，像素是重采样出来的，
所以不会出现透明缺口，裙摆跟着轻微晃。

用法：python -X utf8 走路条带_软放大.py 1 9
只写 F:\Daodao\_diag_look，不动 assets，验收满意再覆盖。
"""
import os, sys
import numpy as np
from PIL import Image

A = r"F:\Daodao\src\_apk\assets"
OUT = r"F:\Daodao\_diag_look"


def hem_of(a):
    al = a[..., 3] > 60
    H = a.shape[0]
    widths = np.array([(np.where(al[y])[0].max() - np.where(al[y])[0].min() + 1) if al[y].any() else 0
                       for y in range(H)])
    maxw = widths.max()
    for y in range(H - 1, 0, -1):
        if widths[y] > maxw * 0.5:
            return y
    return int(H * 0.62)


def warp(a, y0, amp_scale, amp_shift, phase):
    H, W = a.shape[:2]
    ys = np.arange(H)[:, None]
    t = np.clip((ys - y0) / float(max(1, H - y0)), 0, 1) ** 1.5
    xs = np.arange(W)[None, :]
    cx = (np.where((a[..., 3] > 40).any(0))[0].min() + np.where((a[..., 3] > 40).any(0))[0].max()) / 2.0
    s = amp_scale * np.sin(phase) * t                     # 正=放大，负=收窄
    dx = amp_shift * np.sin(phase) * t
    src_x = cx + (xs - cx) * (1.0 - s) - dx
    src_x = np.clip(src_x, 0, W - 1).astype(np.float32)
    x0 = np.floor(src_x).astype(np.int32)
    x1 = np.clip(x0 + 1, 0, W - 1)
    fx = (src_x - x0)[..., None]
    # 纵向不动：每个输出行都采样同一行
    row = np.broadcast_to(ys, (H, W))
    p0 = a[row, x0].astype(np.float32)
    p1 = a[row, x1].astype(np.float32)
    out = p0 * (1 - fx) + p1 * fx
    return out.astype(np.uint8)


def band_stats(frames):
    wid, cxx = [], []
    for f in frames:
        a = np.array(f)
        al = a[..., 3]
        ys = np.where(al > 40)[0]
        bot = ys.max()
        bm = al[max(0, bot - 6):bot + 1, :] > 40
        cols = np.where(bm.any(axis=0))[0]
        wid.append(int(cols.max() - cols.min() + 1))
        cxx.append((cols.min() + cols.max()) / 2.0)
    return min(wid), max(wid), max(cxx) - min(cxx)


def build(sp, amp_scale, amp_shift):
    im = Image.open(os.path.join(A, "walk8_%d.png" % sp)).convert("RGBA")
    w = im.width // 8
    frames = []
    for i in range(8):
        a = np.array(im.crop((i * w, 0, (i + 1) * w, im.height)))
        y0 = hem_of(a)
        out = warp(a, y0, amp_scale, amp_shift, 2 * np.pi * i / 8)
        frames.append(Image.fromarray(out, "RGBA"))
    return frames


def preview(frames, path):
    w, h = frames[0].size
    out = Image.new("RGBA", (w * 4, h * 2), (250, 250, 250, 255))
    for i, f in enumerate(frames):
        bg = Image.new("RGBA", (w, h), (250, 250, 250, 255))
        bg.alpha_composite(f)
        out.paste(bg, ((i % 4) * w, (i // 4) * h))
    out.convert("RGB").save(path)


def main():
    sps = [int(x) for x in sys.argv[1:]] or [1]
    os.makedirs(OUT, exist_ok=True)
    for sp in sps:
        h = Image.open(os.path.join(A, "walk8_%d.png" % sp)).height
        target = h * 0.08
        best = None
        for sc in [0.18, 0.26, 0.34, 0.42, 0.50]:
            for sh in [4, 8, 12]:
                fr = build(sp, sc, sh)
                lo, hi, cd = band_stats(fr)
                gained = (hi - lo)
                if gained >= target:
                    best = (sc, sh, fr, lo, hi, cd)
                    break
            if best:
                break
        if not best:
            sc, sh = 0.50, 12
            fr = build(sp, sc, sh)
            lo, hi, cd = band_stats(fr)
            best = (sc, sh, fr, lo, hi, cd)
        sc, sh, fr, lo, hi, cd = best
        print("sp%d 软放大 横向=%.2f 摆动=%dpx 脚底带宽 %d~%dpx 极差 %.2f%%高 中心极差 %.1fpx" %
              (sp, sc, sh, lo, hi, 100.0 * (hi - lo) / h, cd))
        preview(fr, os.path.join(OUT, "软放大_%d号.png" % sp))
        for i, f in enumerate(fr):
            f.save(os.path.join(OUT, "_warp_%d_%d.png" % (sp, i + 1)))


if __name__ == "__main__":
    main()
