# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np
im = Image.open(r'F:\Daodao\_tmp\sp12_probe\FACES_12_new.png').convert('RGBA')
a = np.array(im).astype(int)
r, g, b, al = a[:, :, 0], a[:, :, 1], a[:, :, 2], a[:, :, 3]
skin = (al > 200) & (r > 150) & (r > g + 15) & (g > b - 10) & (b < r - 25) & (r < 255)
for name, x0, x1, y0, y1 in [('left_hand', 90, 130, 205, 260), ('right_hand', 170, 205, 205, 260)]:
    m = skin[y0:y1, x0:x1]
    ys, xs = np.where(m)
    if len(xs):
        print(name, 'n', len(xs), 'centroid (%.1f, %.1f)' % (xs.mean() + x0, ys.mean() + y0),
              'bbox', xs.min() + x0, ys.min() + y0, xs.max() + x0, ys.max() + y0)
# also full body column extents at y=230 and overall arm tips
for y in [220, 225, 230, 235, 240, 245, 250]:
    xs = np.where(al[y] > 200)[0]
    print(y, xs.min(), xs.max())
# body center x from upper mask
xs = np.where(al[100:300] > 20)[1]
