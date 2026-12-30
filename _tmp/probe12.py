# -*- coding: utf-8 -*-
import sys
from PIL import Image
import numpy as np
p = r'F:\Daodao\_tmp\sp12_probe\FACES_12.webp'
im = Image.open(p).convert('RGBA')
a = np.array(im)
print('size', im.size)
al = a[:, :, 3]
print('alpha hist: 0:', (al == 0).sum(), ' 1-254:', ((al > 0) & (al < 255)).sum(), ' 255:', (al == 255).sum())
ys, xs = np.where(al > 0)
print('bbox non-transparent', xs.min(), ys.min(), xs.max(), ys.max())
# bottom rows: count opaque and white-ish
h, w = al.shape
for y in range(h - 1, max(h - 60, 0), -1):
    row = a[y]
    op = row[:, 3] > 128
    n = op.sum()
    if n == 0:
        continue
    whit = (op & (row[:, 0] > 225) & (row[:, 1] > 225) & (row[:, 2] > 220)).sum()
    print('y=%3d op=%3d white=%3d xmin=%3d xmax=%3d meanRGB(op)=%s' % (
        y, n, whit, np.where(op)[0].min() if n else -1, np.where(op)[0].max() if n else -1,
        np.round(row[op][:, :3].mean(axis=0), 1) if n else ''))
