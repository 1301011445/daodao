# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np
src = Image.open(r'F:\Daodao\形象\立绘_少年_20261220\after\少年_立绘_v71_MediaKit抠图.png').convert('RGBA')
cur = Image.open(r'F:\Daodao\_tmp\sp12_probe\FACES_12.webp').convert('RGBA')
rs = src.resize((280, 420), Image.LANCZOS)
a = np.array(cur).astype(int); b = np.array(rs).astype(int)

def bbox(a, ymax=420, ymin=0):
    m = a[ymin:ymax, :, 3] > 20
    ys, xs = np.where(m)
    return (int(xs.min()), int(ys.min()) + ymin, int(xs.max()), int(ys.max()) + ymin, int(m.sum()))

print('cur all', bbox(a), ' cur upper<370', bbox(a, 370))
print('v71 all', bbox(b), ' v71 upper<370', bbox(b, 370))
# Compare bounding box width in upper region
for y in [100, 150, 200, 250, 300, 350, 370]:
    ca = np.where(a[y, :, 3] > 20)[0]
    cb = np.where(b[y, :, 3] > 20)[0]
    print(y, 'cur', (ca.min(), ca.max()) if len(ca) else None, 'v71', (cb.min(), cb.max()) if len(cb) else None)
