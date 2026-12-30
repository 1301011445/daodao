# -*- coding: utf-8 -*-
from PIL import Image
import os
src = r'F:\Daodao\形象\立绘_少年_20261220\after\少年_立绘_v71_MediaKit抠图.png'
im = Image.open(src).convert('RGBA')
w, h = im.size
# crop bottom 25%
crop = im.crop((0, int(h * 0.72), w, h))
cw, ch = crop.size
sc = 760 / cw
crop = crop.resize((760, int(ch * sc)), Image.LANCZOS)
bg = Image.new('RGBA', crop.size, (60, 160, 200, 255))
comp = Image.alpha_composite(bg, crop).convert('RGB')
out = r'F:\Daodao\_tmp\sp12_probe\v71_bottom_teal.png'
comp.save(out)
print(out, crop.size)

# check whether other sp12-related assets have white patch: walk8_12_1..8 and ride
import numpy as np
def white_bottom(fn):
    a = Image.open(fn).convert('RGBA')
    arr = np.array(a).astype(int)
    hh, ww = arr.shape[:2]
    rgb = arr[:, :, :3]; al = arr[:, :, 3]
    mn = rgb.min(axis=2); mx = rgb.max(axis=2)
    wm = (al > 20) & (mn >= 228) & ((mx - mn) <= 16)
    low = wm[int(hh * 0.85):]
    return int(low.sum())

for i in range(1, 9):
    f = r'F:\Daodao\形象\动作\walk8_12_v4_rig_20261221\after\walk8_12_%d.png' % i
    if os.path.exists(f):
        print('walk8_12_%d' % i, white_bottom(f))
for f in [r'F:\Daodao\src\_apk\assets\stand_12.png', r'F:\Daodao\src\_apk\assets\ride_12.png', r'F:\Daodao\src\_apk\assets\ridef_12.png', r'F:\Daodao\src\_apk\assets\wave_12.png', r'F:\Daodao\src\_apk\assets\walk8_12.png']:
    if os.path.exists(f):
        print(os.path.basename(f), white_bottom(f))
