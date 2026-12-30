# -*- coding: utf-8 -*-
import io, re
from PIL import Image
import numpy as np
t = io.open(r'F:\Daodao\src\_apk\assets\dao.html', encoding='utf-8', errors='replace').read()
for nm in ['MOUTH_X', 'MOUTH_Y', 'MOUTH_W', 'EYE_X', 'EYE_Y']:
    i = t.find('var ' + nm)
    if i >= 0:
        print(t[i:t.find(';', i) + 1])

old = Image.open(r'F:\Daodao\_tmp\sp12_probe\FACES_12.webp').convert('RGBA')
new = Image.open(r'F:\Daodao\_tmp\sp12_probe\FACES_12_new.png').convert('RGBA')
for nm, im in [('old', old), ('new', new)]:
    a = np.array(im).astype(int)
    al = a[:, :, 3] > 20
    for y in [30, 40, 50, 60, 70, 80, 90]:
        xs = np.where(al[y])[0]
        print(nm, y, xs.min(), xs.max(), 'cx %.1f' % ((xs.min() + xs.max()) / 2))
