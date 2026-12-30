# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np
im = Image.open(r'F:\Daodao\_tmp\sp12_probe\FACES_12.webp').convert('RGBA')
a = np.array(im).astype(int)
h, w = a.shape[:2]
rgb = a[:, :, :3]; al = a[:, :, 3]
mn = rgb.min(axis=2); mx = rgb.max(axis=2)
whiteish = (al > 20) & (mn >= 228) & ((mx - mn) <= 16)


def runs(mask_row):
    res = []
    s = None
    for x, v in enumerate(mask_row):
        if v and s is None:
            s = x
        elif not v and s is not None:
            res.append((s, x - 1)); s = None
    if s is not None:
        res.append((s, len(mask_row) - 1))
    return res


for y in range(20, h, 8):
    rs = runs(whiteish[y])
    if rs:
        print(y, rs)
