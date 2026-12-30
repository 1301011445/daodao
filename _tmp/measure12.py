# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np

def stats(im, name):
    a = np.array(im.convert('RGBA')).astype(int)
    al = a[:, :, 3]
    dark = (al > 128) & (a[:, :, :3].max(axis=2) < 90)
    ys, xs = np.where(dark)
    op = al > 20
    ys2, xs2 = np.where(op)
    print(name, 'size', im.size, 'opaque top', ys2.min(), 'bottom', ys2.max(),
          '| dark(shoes) y', ys.min(), ys.max(), 'x', xs.min(), xs.max())

cur = Image.open(r'F:\Daodao\_tmp\sp12_probe\FACES_12.webp')
v71 = Image.open(r'F:\Daodao\形象\立绘_少年_20261220\after\少年_立绘_v71_MediaKit抠图.png')
stats(cur, 'cur FACES12')
stats(v71, 'v71 1256')
# where is head top & body center in cur excluding bottom 30 rows
a = np.array(cur.convert('RGBA')).astype(int)
op = a[:, :, 3] > 20
for y in [24, 30, 50, 380, 390, 395, 400, 405, 410, 413]:
    xs = np.where(op[y])[0]
    print('cur row', y, (xs.min(), xs.max(), len(xs)) if len(xs) else None)
