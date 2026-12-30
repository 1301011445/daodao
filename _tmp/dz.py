# -*- coding: utf-8 -*-
from PIL import Image
ims = []
for i in range(4):
    im = Image.open(r'F:\Daodao\_tmp\sp12_probe\dtune_%d.png' % i)
    c = im.crop((255, 60, 380, 270)).resize((375, 630), Image.NEAREST)
    ims.append(c)
tt = Image.new('RGB', (385 * 4, 630), (0, 0, 0))
for i, im in enumerate(ims):
    tt.paste(im, (i * 385, 0))
tt.save(r'F:\Daodao\_tmp\sp12_probe\dtune_zoom.png')
print('ok')
