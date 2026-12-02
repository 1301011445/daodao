# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np

for tag, p in [('before', r'F:\Daodao\_bak\defringe_20261202\stand_7.png'),
               ('after', r'F:\Daodao\src\_apk\assets\stand_7.png')]:
    im = Image.open(p).convert('RGBA')
    a = np.array(im).astype(np.int16)
    al = a[:, :, 3]
    rgb = a[:, :, :3]
    trans = al == 0
    near = trans & (rgb.min(axis=2) > 235)
    # 透明但 RGB 偏白的像素占比（滤波时会把白渗到边缘）
    print(tag, 'size', im.size, 'alpha0=%d' % trans.sum(), 'alpha0_white=%d' % near.sum(),
          'ratio=%.1f%%' % (100.0 * near.sum() / max(1, trans.sum())))
    # 半透明带（1..200）的亮度均值
    semi = (al > 0) & (al < 200)
    print('   semi=%d meanL=%.1f' % (semi.sum(), rgb[semi].mean() if semi.sum() else 0))
