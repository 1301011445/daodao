# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np
old = Image.open(r'F:\Daodao\_tmp\sp12_probe\FACES_12.webp').convert('RGBA')
new = Image.open(r'F:\Daodao\_tmp\sp12_probe\FACES_12_new.png').convert('RGBA')

def hand(im, x0, x1):
    a = np.array(im).astype(int)
    r, g, b, al = a[:, :, 0], a[:, :, 1], a[:, :, 2], a[:, :, 3]
    skin = (al > 200) & (r > 150) & (r > g + 15) & (g > b - 10) & (b < r - 25)
    m = skin[210:246, x0:x1]
    ys, xs = np.where(m)
    return (xs.mean() + x0, ys.mean() + 210, len(xs))

print('old hands', hand(old, 90, 140), hand(old, 170, 215))
print('new hands', hand(new, 90, 130), hand(new, 170, 205))
print('old anchor px x=%.1f y=%.1f -> 0.6893,0.5509' % (0.6893 * 280, 0.5509 * 420))
a = np.array(new).astype(int)
al = a[:, :, 3]
r = a[:, :, 0]; g = a[:, :, 1]; b = a[:, :, 2]
skin = (al > 200) & (r > 150) & (r > g + 15) & (g > b - 10) & (b < r - 25)
for y in range(212, 248, 2):
    xs = np.where(skin[y, 165:205])[0]
    if len(xs):
        print('R y=%d x=%d..%d w=%d' % (y, xs.min() + 165, xs.max() + 165, len(xs)))
