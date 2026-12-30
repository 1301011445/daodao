# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np

def stats(p, windows):
    im = Image.open(p).convert('RGBA')
    a = np.asarray(im).astype(int)
    h, w = a.shape[:2]
    r, g, b, al = a[:, :, 0], a[:, :, 1], a[:, :, 2], a[:, :, 3]
    skin = (al > 200) & (r > 150) & (r > g + 15) & (g > b - 10) & (b < r - 25)
    print(p, im.size)
    for (y0, y1, x0) in windows:
        m = skin[y0:y1, x0:]
        ys, xs = np.where(m)
        if len(xs):
            print('  win y[%d,%d) x>=%d: n=%d centroid (%.1f, %.1f) bbox x(%d..%d) y(%d..%d)' % (
                y0, y1, x0, len(xs), xs.mean() + x0, ys.mean() + y0, xs.min() + x0, xs.max() + x0, ys.min() + y0, ys.max() + y0))

stats(r'F:\Daodao\_tmp\sp12_probe\FACES_12_new.png', [(210, 246, 150), (215, 245, 150), (220, 245, 150)])
stats(r'F:\Daodao\src\桌面分身\_bundle\face_12.png', [(236, 278, 150), (240, 278, 150), (230, 278, 150), (245, 275, 150)])
