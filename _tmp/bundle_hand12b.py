# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np
b = Image.open(r'F:\Daodao\src\桌面分身\_bundle\face_12.png').convert('RGBA')
a = np.array(b).astype(int)
r, g, bl, al = a[:, :, 0], a[:, :, 1], a[:, :, 2], a[:, :, 3]
skin = (al > 200) & (r > 150) & (r > g + 15) & (g > bl - 10) & (bl < r - 25)
for nm, x0, x1, y0, y1 in [('L', 70, 120, 200, 290), ('R', 165, 210, 200, 290)]:
    m = skin[y0:y1, x0:x1]
    ys, xs = np.where(m)
    print(nm, 'n', len(xs), 'centroid (%.1f, %.1f)' % (xs.mean() + x0, ys.mean() + y0),
          'bbox', xs.min() + x0, ys.min() + y0, xs.max() + x0, ys.max() + y0)
# per-row widths of R hand to locate palm
for y in range(215, 280, 4):
    xs = np.where(skin[y, 160:215])[0]
    print(y, (xs.min() + 160, xs.max() + 160) if len(xs) else None)
