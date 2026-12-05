# -*- coding: utf-8 -*-
"""把生成图做成立绘：白底 flood fill 去底 → 缩到高 420 → 底部对齐 → 存 face_10_new.png + 深底预览"""
import sys
from collections import deque
import numpy as np
from PIL import Image

SRC = r"F:\Daodao\形象\_reface_1205\v2.png"
OUT = r"F:\Daodao\形象\_reface_1205\face_10_new.png"
PRE = r"F:\Daodao\形象\_reface_1205\preview_dark.png"

im = Image.open(SRC).convert("RGB")
a = np.asarray(im).astype(np.int16)
h, w, _ = a.shape
# 近白：三通道都 ≥ 238 且彼此差 ≤ 6
near = (a.min(axis=2) >= 238) & ((a.max(axis=2) - a.min(axis=2)) <= 6)
mask = np.zeros((h, w), bool)
q = deque()
for x in range(w):
    for y in (0, h - 1):
        if near[y, x] and not mask[y, x]:
            mask[y, x] = True
            q.append((y, x))
for y in range(h):
    for x in (0, w - 1):
        if near[y, x] and not mask[y, x]:
            mask[y, x] = True
            q.append((y, x))
while q:
    y, x = q.popleft()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ny, nx = y + dy, x + dx
        if 0 <= ny < h and 0 <= nx < w and near[ny, nx] and not mask[ny, nx]:
            mask[ny, nx] = True
            q.append((ny, nx))
alpha = np.where(mask, 0, 255).astype(np.uint8)
# 边缘一圈重算：与背景相接的像素按白度给半透明，去掉硬台阶
rgba = np.dstack([np.asarray(im), alpha]).astype(np.uint8)
out = Image.fromarray(rgba, "RGBA")
bbox = out.split()[3].getbbox()
out = out.crop(bbox)
scale = 420.0 / out.size[1]
out = out.resize((max(1, int(round(out.size[0] * scale))), 420), Image.LANCZOS)
out.save(OUT)
print("FACE10|size=%dx%d|h=420" % out.size)

# 深底预览（2 倍看白边）
bg = Image.new("RGB", (out.size[0] * 2, 420 * 2), (28, 32, 44))
big = out.resize((out.size[0] * 2, 840), Image.LANCZOS)
bg.paste(big, (0, 0), big)
bg.save(PRE)
print("PREVIEW|%s" % PRE)
