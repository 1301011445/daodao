# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np, os
p = r'F:\Daodao\_tmp\sp12_probe\FACES_12.webp'
im = Image.open(p).convert('RGBA')
bg = Image.new('RGBA', im.size, (60, 160, 200, 255))  # teal bg
comp = Image.alpha_composite(bg, im).convert('RGB')
out = r'F:\Daodao\_tmp\sp12_probe\FACES_12_on_teal.png'
comp.save(out)
# also crop bottom half enlarged x2
w, h = im.size
crop = comp.crop((0, h - 180, w, h)).resize((w * 2, 360), Image.NEAREST)
crop.save(r'F:\Daodao\_tmp\sp12_probe\FACES_12_bottom_x2.png')
print(out)
