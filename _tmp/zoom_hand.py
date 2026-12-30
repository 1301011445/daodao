# -*- coding: utf-8 -*-
from PIL import Image
ims = []
for i in range(4):
    im = Image.open(r'F:\Daodao\_tmp\sp12_probe\tune_%d.png' % i)
    # canvas 2x: hand at canvas (150.5, 86) -> 2x (301,172)
    c = im.crop((270, 90, 360, 250)).resize((270, 480), Image.NEAREST)
    ims.append(c)
tt = Image.new('RGB', (280 * 4, 480), (0, 0, 0))
for i, im in enumerate(ims):
    tt.paste(im, (i * 280, 0))
tt.save(r'F:\Daodao\_tmp\sp12_probe\tune_hand_zoom.png')
