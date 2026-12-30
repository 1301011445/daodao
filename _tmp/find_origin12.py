# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np, glob, os
cur = Image.open(r'F:\Daodao\_tmp\sp12_probe\FACES_12.webp').convert('RGBA')
a = np.array(cur).astype(int)
upper = np.zeros(a.shape[:2], bool); upper[:350] = True

cands = []
for pat in [r'F:\Daodao\_bak\**\face_12.png*', r'F:\Daodao\src\**\face_12.png', r'F:\Daodao\**\stand_12.png', r'F:\Daodao\形象\立绘_少年_20261220\**\*.png']:
    cands += [p for p in glob.glob(pat, recursive=True) if os.path.getsize(p) > 0]
seen = set(); res = []
for p in cands:
    if p in seen: continue
    seen.add(p)
    try:
        im = Image.open(p).convert('RGBA')
        rs = im.resize((280, 420), Image.LANCZOS)
        b = np.array(rs).astype(int)
        m = (a[:, :, 3] > 200) & (b[:, :, 3] > 200) & upper
        if m.sum() < 500: continue
        d = np.abs(a[:, :, :3] - b[:, :, :3]).mean(axis=2)
        res.append((float(d[m].mean()), int(m.sum()), p))
    except Exception as e:
        pass
res.sort()
for d, n, p in res[:12]:
    print(round(d, 2), n, p)
