# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'F:\Daodao\_tmp')
from render12 import render
from PIL import Image
BUN = r'F:\Daodao\src\桌面分身\_bundle\face_12.png'
render(BUN, 0.6893, 0.5509, r'F:\Daodao\_tmp\sp12_probe\r_desk_old.png')
render(BUN, 0.6643, 0.4844, r'F:\Daodao\_tmp\sp12_probe\r_desk_new.png')
ims = [Image.open(r'F:\Daodao\_tmp\sp12_probe\r_desk_%s.png' % k).crop((230, 20, 470, 380)).resize((360, 540), Image.NEAREST) for k in ['old', 'new']]
tt = Image.new('RGB', (740, 540), (0, 0, 0))
tt.paste(ims[0], (0, 0)); tt.paste(ims[1], (380, 0))
tt.save(r'F:\Daodao\_tmp\sp12_probe\desk_cmp.png')
print('ok')
