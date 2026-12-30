# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np, os
files = [
    r'F:\Daodao\形象\立绘_少年_20261220\after\少年_立绘_v71_MediaKit抠图.png',
    r'F:\Daodao\形象\立绘_少年_20261220\after\少年_stand_12_新_192x384.png',
    r'F:\Daodao\形象\立绘_少年_20261220\before\少年_站姿_v70_源_1256x1877.png',
    r'F:\Daodao\形象\立绘_少年_20261220\before\少年_stand_12_旧_192x384.png',
    r'F:\Daodao\形象\白边修复_20261226\view\白边修复前后_sp12_20261226.png',
]
for f in files:
    if not os.path.exists(f):
        print('MISSING', f); continue
    im = Image.open(f)
    print(os.path.basename(f), im.size, im.mode, os.path.getsize(f))
# look for apk stand_12.png and bundle face_12
for f in [r'F:\Daodao\src\_apk\assets\stand_12.png', r'F:\Daodao\src\_apk\assets\walk8_12.png']:
    if os.path.exists(f):
        im = Image.open(f); print(f, im.size, im.mode)
