# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np

def bbox(im):
    a = np.array(im.convert('RGBA'))[:, :, 3] > 20
    ys, xs = np.where(a)
    return (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()), int(a.sum()))

old = Image.open(r'F:\Daodao\_bak\_bundle_20261122_despill\face_12.png').convert('RGBA')
new = Image.open(r'F:\Daodao\src\桌面分身\_bundle\face_12.png').convert('RGBA')
cur = Image.open(r'F:\Daodao\_tmp\sp12_probe\FACES_12.webp').convert('RGBA')
print('old bundle', old.size, bbox(old))
print('new bundle', new.size, bbox(new))
print('cur FACES', cur.size, bbox(cur))

o420 = old.resize((280, 420), Image.LANCZOS)
a = np.array(cur).astype(int); b = np.array(o420).astype(int)
m = (a[:, :, 3] > 200) & (b[:, :, 3] > 200); m[370:] = False
d = np.abs(a[:, :, :3] - b[:, :, :3]).mean(axis=2)
print('cur vs old-bundle-resized upper meandiff', round(float(d[m].mean()), 2), 'overlap', int(m.sum()))
print('old420 bbox', bbox(o420))

n420 = new.resize((280, 420), Image.LANCZOS)
print('new420 bbox', bbox(n420))
n420.save(r'F:\Daodao\_tmp\sp12_probe\newFACES12_cand.png')
bg = Image.new('RGBA', n420.size, (60, 160, 200, 255))
Image.alpha_composite(bg, n420).convert('RGB').save(r'F:\Daodao\_tmp\sp12_probe\newFACES12_teal.png')
# check any white residue low area on new420
c = np.array(n420).astype(int)
rgb = c[:, :, :3]; al = c[:, :, 3]
mn = rgb.min(axis=2); mx = rgb.max(axis=2)
wm = (al > 20) & (mn >= 228) & ((mx - mn) <= 16)
print('new420 whiteish count total', int(wm.sum()), 'bottom(<y>390) whiteish', int(wm[390:].sum()))
