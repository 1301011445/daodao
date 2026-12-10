# -*- coding: utf-8 -*-
import os, numpy as np
from PIL import Image
from collections import deque

RAW = 'F:/Daodao/tools/形象/坐骑/_raw'
OUT_A = 'F:/Daodao/src/_apk/assets'
OUT_B = 'F:/Daodao/src/桌面分身/_bundle'
JOBS = [
    ('ridef_10_raw_new.png', 'ridef_10.png', '独角兽'),
    ('ridefc10_raw.png', 'ridefc10.png', '祥云'),
    ('ridefh10_raw.png', 'ridefh10.png', '木马'),
    ('ridefs10_raw.png', 'ridefs10.png', '飞剑'),
    ('ridefd10_raw.png', 'ridefd10.png', '小鹿'),
    ('ridefp10_raw.png', 'ridefp10.png', '纸鹤'),
]

def dewhite(im):
    im = im.convert('RGBA'); a = np.array(im)
    h, w = a.shape[:2]; rgb = a[..., :3]; al = a[..., 3]
    white = (rgb[..., 0] > 235) & (rgb[..., 1] > 235) & (rgb[..., 2] > 235)
    bg = np.zeros((h, w), bool); dq = deque()
    for x in range(w):
        for y in (0, h - 1):
            if white[y, x] and not bg[y, x]: bg[y, x] = True; dq.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if white[y, x] and not bg[y, x]: bg[y, x] = True; dq.append((y, x))
    while dq:
        y, x = dq.popleft()
        for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
            ny, nx = y+dy, x+dx
            if 0 <= ny < h and 0 <= nx < w and white[ny, nx] and not bg[ny, nx]:
                bg[ny, nx] = True; dq.append((ny, nx))
    al[bg] = 0
    a[..., :3][al < 40] = 0
    return Image.fromarray(a, 'RGBA')

def bbox(im):
    al = np.array(im)[..., 3] > 40
    ys, xs = np.where(al)
    return xs.min(), ys.min(), xs.max()+1, ys.max()+1

for src, dst, nm in JOBS:
    s = os.path.join(RAW, src)
    if not os.path.exists(s):
        print('缺', src); continue
    im = dewhite(Image.open(s)); im = im.crop(bbox(im))
    sc = 1024 / max(im.size)
    im = im.resize((max(1, int(im.width*sc)), max(1, int(im.height*sc))), Image.LANCZOS)
    im = dewhite(im)
    for od in (OUT_A, OUT_B):
        os.makedirs(od, exist_ok=True); im.save(os.path.join(od, dst))
    aa = np.array(im); op = aa[..., 3] >= 200
    ow = ((aa[..., 0] > 245) & (aa[..., 1] > 245) & (aa[..., 2] > 245) & op).sum()
    print(nm, im.size, 'opaque_white=%.1f%%' % (100*ow/op.sum()))
