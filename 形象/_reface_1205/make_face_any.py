# -*- coding: utf-8 -*-
"""通用立绘出图：白底 flood fill 去底 → 裁 bbox → 缩到高 420 → 存 PNG
用法：python make_face_any.py <源图> <输出图>
近白定义与 make_face10.py 一致：三通道 ≥238 且彼此差 ≤6
"""
import sys
from collections import deque
import numpy as np
from PIL import Image


def trim(src, out):
    im = Image.open(src).convert("RGB")
    a = np.asarray(im).astype(np.int16)
    h, w, _ = a.shape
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
    rgba = np.dstack([np.asarray(im), alpha]).astype(np.uint8)
    o = Image.fromarray(rgba, "RGBA")
    o = o.crop(o.split()[3].getbbox())
    scale = 420.0 / o.size[1]
    o = o.resize((max(1, int(round(o.size[0] * scale))), 420), Image.LANCZOS)
    o.save(out)
    print("FACE|%s|%dx%d" % (out.split("\\")[-1], o.size[0], o.size[1]))
    return o


if __name__ == "__main__":
    trim(sys.argv[1], sys.argv[2])
