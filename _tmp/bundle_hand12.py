# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np

b = Image.open(r'F:\Daodao\src\桌面分身\_bundle\face_12.png').convert('RGBA')
a = np.array(b).astype(int)
h, w = a.shape[:2]
r, g, bl, al = a[:, :, 0], a[:, :, 1], a[:, :, 2], a[:, :, 3]
skin = (al > 200) & (r > 150) & (r > g + 15) & (g > bl - 10) & (bl < r - 25)
# find hands: search rows in middle-lower area
ys, xs = np.where(skin)
print('bundle', b.size, 'skin y range', ys.min(), ys.max())
# arm/hand regions: investigate skin clusters by rows in lower half
for y in range(int(h * 0.40), int(h * 0.62), 8):
    xx = np.where(skin[y])[0]
    if len(xx):
        # split into groups
        groups = np.split(xx, np.where(np.diff(xx) > 4)[0] + 1)
        print(y, [(int(gp.min()), int(gp.max())) for gp in groups])
# also check white ink cleanliness at bottom
rgb = a[:, :, :3]; mn = rgb.min(axis=2); mx = rgb.max(axis=2)
wm = (al > 20) & (mn >= 228) & ((mx - mn) <= 16)
print('bundle whiteish bottom', int(wm[int(h * 0.80):].sum()), 'total', int(wm.sum()))
