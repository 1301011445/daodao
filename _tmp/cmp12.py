# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np

src = Image.open(r'F:\Daodao\形象\立绘_少年_20261220\after\少年_立绘_v71_MediaKit抠图.png').convert('RGBA')
cur = Image.open(r'F:\Daodao\_tmp\sp12_probe\FACES_12.webp').convert('RGBA')
rs = src.resize((280, 420), Image.LANCZOS)

def bbox(im):
    a = np.array(im)[:, :, 3] > 20
    ys, xs = np.where(a)
    return (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()), int(a.sum()))

print('v71 resize bbox', bbox(rs))
print('current FACES_12 bbox', bbox(cur))
# overlay diff: side-by-side preview
w, h = 280, 420
canvas = Image.new('RGBA', (w * 2 + 10, h), (60, 160, 200, 255))
canvas.alpha_composite(cur, (0, 0))
canvas.alpha_composite(rs, (w + 10, 0))
canvas.convert('RGB').save(r'F:\Daodao\_tmp\sp12_probe\cmp_cur_vs_v71.png')
# also check RGB similarity in torso region (mask both opaque)
a = np.array(cur).astype(int); b = np.array(rs).astype(int)
m = (a[:, :, 3] > 200) & (b[:, :, 3] > 200)
m[:300] = False
d = np.abs(a[:, :, :3] - b[:, :, :3]).mean(axis=2)
print('lower overlap px', int(m.sum()), 'mean abs diff', float(d[m].mean()))
# check if maybe FACES_12 = resize of another source: 少年_站姿_v70_源
v70 = Image.open(r'F:\Daodao\形象\立绘_少年_20261220\before\少年_站姿_v70_源_1256x1877.png').convert('RGBA')
print('v70 bbox', bbox(v70))
rs70 = v70.resize((280, 420), Image.LANCZOS)
b2 = np.array(rs70).astype(int)
m2 = (a[:, :, 3] > 200) & (b2[:, :, 3] > 200)
m2[:300] = False
d2 = np.abs(a[:, :, :3] - b2[:, :, :3]).mean(axis=2)
print('vs v70 mean abs diff', float(d2[m2].mean()), 'bbox', bbox(rs70))
