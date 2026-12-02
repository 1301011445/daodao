# -*- coding: utf-8 -*-
from PIL import Image

A = r'F:\Daodao\src\桌面分身\_bundle'
W, H = 380, 235
CY = 182
TH = 533.0            # faces 高度量级（与桌面 W/H 缩放相关，仅用于对齐比例）

def load(n):
    return Image.open(A + '\\' + n).convert('RGBA')

def panel(mount, sp, seat, dxf, tag):
    bg = Image.new('RGBA', (W, H), (255, 255, 255, 255))
    mh = TH * 0.86
    mt = load('mount_' + mount + '.png')
    mw = mh * mt.width / mt.height
    top = -mh * 0.94
    saddle = top + mh * seat
    base = CY + 66
    m = mt.resize((int(mw), int(mh)), Image.LANCZOS)
    bg.alpha_composite(m, (int(W / 2 - mw / 2 + mw * dxf), int(base + top)))
    rd = load('ride_%d.png' % sp)
    rh = mh * 0.72
    rw = rh * rd.width / rd.height
    seatR = [0.606, 0.668, 0.680, 0.665, 0.680, 0.652, 0.680, 0.579, 0.600, 0.667, 0.680, 0.608, 0.597, 0.680][sp]
    r = rd.resize((int(rw), int(rh)), Image.LANCZOS)
    bg.alpha_composite(r, (int(W / 2 - rw / 2 + mw * dxf), int(base + saddle - rh * seatR)))
    return bg.convert('RGB')

cases = []
for seat in (0.44, 0.50, 0.56):
    for dxf in (0.04, 0.10, 0.16):
        cases.append((seat, dxf))

out = Image.new('RGB', (W * 3, H * 3), (255, 255, 255))
for i, (seat, dxf) in enumerate(cases):
    p = panel('horse', 8, seat, dxf, '')
    out.paste(p, (W * (i % 3), H * (i // 3)))
out.save(r'F:\Daodao\_bak\grid_horse.png')
print('rows=seat 0.44/0.50/0.56, cols=dx 0.04/0.10/0.16', out.size)
