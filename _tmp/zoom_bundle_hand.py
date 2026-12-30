# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw
import numpy as np
im = Image.open(r'F:\Daodao\src\桌面分身\_bundle\face_12.png').convert('RGBA')
bg = Image.new('RGBA', im.size, (40, 140, 200, 255))
comp = Image.alpha_composite(bg, im).convert('RGB')
box = (150, 180, 230, 300)
cr = comp.crop(box).resize(((box[2]-box[0]) * 5, (box[3]-box[1]) * 5), Image.NEAREST)
d = ImageDraw.Draw(cr)
for gy in range(box[1], box[3] + 1, 10):
    Y = (gy - box[1]) * 5
    d.line([(0, Y), (cr.size[0], Y)], fill=(255, 0, 0), width=1)
    d.text((2, Y + 2), str(gy), fill=(255, 255, 0))
for gx in range(box[0], box[2] + 1, 10):
    X = (gx - box[0]) * 5
    d.line([(X, 0), (X, cr.size[1])], fill=(255, 0, 0), width=1)
    d.text((X + 2, 2), str(gx), fill=(255, 255, 0))
cr.save(r'F:\Daodao\_tmp\sp12_probe\bundle_hand_grid.png')
print(cr.size)
