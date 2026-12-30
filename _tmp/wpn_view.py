# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw
im = Image.open(r'F:\Daodao\_tmp\sp12_probe\weapon_sword.png').convert('RGBA')
bg = Image.new('RGBA', im.size, (40, 140, 200, 255))
c = Image.alpha_composite(bg, im).convert('RGB').resize((384, 384), Image.NEAREST)
d = ImageDraw.Draw(c)
gx, gy = 0.79 * 384, 0.19 * 384
d.ellipse([gx - 6, gy - 6, gx + 6, gy + 6], outline=(255, 0, 0), width=2)
c.save(r'F:\Daodao\_tmp\sp12_probe\weapon_grip_mark.png')
# print alpha bbox of weapon
import numpy as np
a = np.array(im)[:, :, 3] > 30
ys, xs = np.where(a)
print('weapon alpha bbox', xs.min(), ys.min(), xs.max(), ys.max())
