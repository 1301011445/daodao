# -*- coding: utf-8 -*-
"""诊断立绘白边：统计 alpha 200-254 的过渡像素里，RGB 仍接近纯白(>=235)的比例。
这批像素在渲染端 Hard() 之后会变成一条硬白边。"""
import glob, os
import numpy as np
from PIL import Image

BUN = r"F:\Daodao\src\桌面分身\_bundle"
rows = []
for p in sorted(glob.glob(os.path.join(BUN, "face_*.png"))):
    nm = os.path.basename(p)
    a = np.asarray(Image.open(p).convert("RGBA")).astype(np.int16)
    al = a[:, :, 3]
    edge = (al >= 200) & (al < 255)
    inner = al >= 255
    if edge.sum() == 0:
        rows.append((nm, 0, 0.0, 0.0))
        continue
    rgb = a[:, :, :3]
    white_edge = edge & (rgb.min(axis=2) >= 235)
    frac = white_edge.sum() / float(edge.sum())
    rows.append((nm, int(edge.sum()), float(frac), float(rgb[edge].mean())))

rows.sort(key=lambda r: -r[2])
for nm, n, frac, mean in rows:
    print("  %-22s edge=%5d whitefrac=%5.1f%% meanRGB=%.0f" % (nm, n, frac * 100, mean))
bad = [r for r in rows if r[2] > 0.30]
print("EDGE|n=%d|over30pct=%d" % (len(rows), len(bad)))
