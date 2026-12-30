# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np

def bbox(im):
    a = np.array(im.convert('RGBA'))[:, :, 3] > 20
    ys, xs = np.where(a)
    return (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()), int(a.sum()))

for f in [r'F:\Daodao\src\桌面分身\_bundle\face_12.png',
          r'F:\Daodao\src\_apk\assets\stand_12.png',
          r'F:\Daodao\形象\立绘_少年_20261220\after\少年_立绘_v71_MediaKit抠图.png',
          r'F:\Daodao\_tmp\sp12_probe\FACES_12.webp']:
    im = Image.open(f)
    print(f.split('\\')[-1], im.size, bbox(im))

# compare bundle face_12 vs v71 resized to 280 wide
src = Image.open(r'F:\Daodao\形象\立绘_少年_20261220\after\少年_立绘_v71_MediaKit抠图.png').convert('RGBA')
w, h = src.size
rsz = src.resize((280, round(h * 280 / w)), Image.LANCZOS)
print('v71 resized 280w ->', rsz.size, bbox(rsz))
bun = Image.open(r'F:\Daodao\src\桌面分身\_bundle\face_12.png').convert('RGBA')
# place rsz onto 280x481 top-aligned? check diffs for offsets dy
a = np.array(bun).astype(int)
for dy in [0, 20, 40, 50, 60, 63]:
    canvas = Image.new('RGBA', (280, 481), (0, 0, 0, 0))
    canvas.alpha_composite(rsz, (0, dy))
    b = np.array(canvas).astype(int)
    m = (a[:, :, 3] > 200) & (b[:, :, 3] > 200)
    d = np.abs(a[:, :, :3] - b[:, :, :3]).mean(axis=2)
    print('dy', dy, 'overlap', int(m.sum()), 'meandiff', round(float(d[m].mean()), 2) if m.sum() else None)
