# -*- coding: utf-8 -*-
from PIL import Image
for k in ['old_oldanchor', 'new_oldanchor', 'new_newanchor']:
    im = Image.open(r'F:\Daodao\_tmp\sp12_probe\r_%s.png' % k)
    box = (240, 20, 470, 380)
    c = im.crop(box).resize((460, 720), Image.NEAREST)
    c.save(r'F:\Daodao\_tmp\sp12_probe\zoom_%s.png' % k)
    print(k, im.size)
