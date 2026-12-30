# -*- coding: utf-8 -*-
"""把新 sp12 立绘编码成 webp，检查体积与不透明度损失。"""
from PIL import Image, features
import numpy as np, os
print('webp support', features.check('webp'))
src = Image.open(r'F:\Daodao\_tmp\sp12_probe\FACES_12_new.png').convert('RGBA')
orig = np.array(src).astype(int)
for q in [92, 88, 82]:
    out = r'F:\Daodao\_tmp\sp12_probe\FACES_12_new_q%d.webp' % q
    src.save(out, 'WEBP', quality=q, method=6)
    back = np.array(Image.open(out).convert('RGBA')).astype(int)
    d = np.abs(back - orig).mean()
    # alpha edge check: how many alpha>0 pixels
    print(q, os.path.getsize(out), 'mean abs diff', round(float(d), 2), 'nonzero alpha', int((back[:, :, 3] > 20).sum()))
# also lossless for reference
out = r'F:\Daodao\_tmp\sp12_probe\FACES_12_new_ll.webp'
src.save(out, 'WEBP', lossless=True, quality=100, method=6)
print('lossless', os.path.getsize(out))
