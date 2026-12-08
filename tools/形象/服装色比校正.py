# -*- coding: utf-8 -*-
"""服装色比校正（2026-08-12 起用 · 2026-12-08 更新）
A4 判的是「定妆立绘」按身高分段里，服装主色的占比与明度是否达标。
本工具只动明度（HSV 的 V），不动色相，避免把浅灰裤改成白裤、把白鞋改成灰鞋；
分段边界做 8px 羽化，不出现横切接缝。

用法：python -X utf8 服装色比校正.py
"""
import os, shutil
import numpy as np
from PIL import Image

ROOT = r"F:\Daodao"
BAK = os.path.join(ROOT, r"_bak\v69_color_20261208")

# (文件, [(分段 y0, y1, 目标明度中位, 混合比例)])
JOBS = [
    (r"形象\v69\少年_立绘_v69.png", [(0.30, 0.52, 238, 0.28), (0.52, 0.88, 176, 0.55)]),
    (r"形象\v69\少女_立绘_v69.png", [(0.90, 1.00, 240, 0.65)]),
]


def char_box(al):
    ys, xs = np.where(al > 40)
    return ys.min(), ys.max(), xs.min(), xs.max()


def adjust(path, bands):
    im = Image.open(path).convert("RGBA")
    a = np.array(im).astype(np.float32)
    al = a[..., 3]
    y0, y1, _, _ = char_box(al)
    h = max(1, y1 - y0 + 1)
    H = a.shape[0]
    yy = np.arange(H)[:, None]
    for (f0, f1, target_v, mix) in bands:
        top = y0 + f0 * h
        bot = y0 + f1 * h
        feather = 20.0
        w = np.clip((yy - (top - feather)) / feather, 0, 1) * np.clip(((bot + feather) - yy) / feather, 0, 1)
        w = w * (al > 40)
        rgb = a[..., :3]
        v = rgb.max(axis=2, keepdims=True)
        scale = np.where(v > 1, target_v / np.maximum(v, 1), 1.0)
        scale = np.clip(scale, 0.6, 2.2)
        newrgb = rgb * (1 - w[..., None] * mix) + np.clip(rgb * scale, 0, 255) * (w[..., None] * mix)
        a[..., :3] = newrgb
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    return im, out


def main():
    os.makedirs(BAK, exist_ok=True)
    for rel, bands in JOBS:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            print("缺图", p); continue
        shutil.copy2(p, os.path.join(BAK, os.path.basename(p)))
        old, new = adjust(p, bands)
        new.save(p, optimize=True)
        print("已改", os.path.basename(p), old.size, "->", new.size, "段数", len(bands))


if __name__ == "__main__":
    main()


