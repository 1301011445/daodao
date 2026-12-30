# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'F:\Daodao\_tmp')
from render12 import render
from PIL import Image

NEW = r'F:\Daodao\_tmp\sp12_probe\FACES_12_new.png'
opts = [(0.6464, 0.5405), (0.6464, 0.5452), (0.6500, 0.5452), (0.6400, 0.5405)]
ims = []
for i, (ax, ay) in enumerate(opts):
    p = r'F:\Daodao\_tmp\sp12_probe\tune_%d.png' % i
    render(NEW, ax, ay, p)
    im = Image.open(p).crop((240, 60, 440, 360)).resize((300, 450), Image.NEAREST)
    ims.append(im)
tt = Image.new('RGB', (300 * len(ims) + 10 * (len(ims) - 1), 450), (0, 0, 0))
x = 0
for im in ims:
    tt.paste(im, (x, 0)); x += 310
tt.save(r'F:\Daodao\_tmp\sp12_probe\tune_row.png')
print(opts)
