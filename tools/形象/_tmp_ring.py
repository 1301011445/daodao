# -*- coding: utf-8 -*-
from PIL import Image, ImageFilter
import numpy as np

def ring_bright(p, w=3):
    im = Image.open(p).convert('RGBA')
    a = np.array(im)
    al = a[:, :, 3]
    t = (al < 8).astype(np.uint8) * 255
    dil = np.array(Image.fromarray(t).filter(ImageFilter.MaxFilter(w * 2 + 1)))
    ring = (dil > 0) & (al >= 8)
    rgb = a[:, :, :3].astype(np.float32)
    L = rgb.mean(axis=2)
    return ring.sum(), L[ring].mean(), np.percentile(L[ring], 90)

for tag, p in [('before', r'F:\Daodao\_bak\defringe_20261202\stand_7.png'),
               ('after', r'F:\Daodao\src\_apk\assets\stand_7.png'),
               ('b_face', r'F:\Daodao\_bak\defringe_20261202\face_7.png'),
               ('a_face', r'F:\Daodao\src\桌面分身\_bundle\face_7.png')]:
    n, m, p90 = ring_bright(p)
    print('%-8s ring=%5d meanL=%6.1f p90=%6.1f' % (tag, n, m, p90))
