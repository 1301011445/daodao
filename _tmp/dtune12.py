# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'F:\Daodao\_tmp')
from render12 import render
from PIL import Image
BUN = r'F:\Daodao\src\桌面分身\_bundle\face_12.png'
opts = [(0.6643, 0.4844), (0.6571, 0.5259), (0.6571, 0.5050), (0.6700, 0.5150)]
ims = []
for i, (ax, ay) in enumerate(opts):
    p = r'F:\Daodao\_tmp\sp12_probe\dtune_%d.png' % i
    render(BUN, ax, ay, p)
    im = Image.open(p).crop((250, 30, 470, 400)).resize((330, 555), Image.NEAREST)
    ims.append(im)
tt = Image.new('RGB', (340 * len(ims), 555), (0, 0, 0))
for i, im in enumerate(ims):
    tt.paste(im, (i * 340, 0))
tt.save(r'F:\Daodao\_tmp\sp12_probe\dtune_row.png')
print(opts)
