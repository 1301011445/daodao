#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""位移场箭头图：把 drawWarp 的 dx,dy 放大 8 倍画在形象上，
   一眼看下半身是不是"左一条腿往前、右一条腿往后"反相，上身是否稳。
"""
import os, math
import numpy as np
from PIL import Image, ImageDraw
import importlib.util

spec = importlib.util.spec_from_file_location('w', '/home/user/道/tools/形象/骨链分腿渲染_v2.py')
w = importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)

OUT = os.path.join(w.ROOT, '形象', '_render_1125c')
f = w.plant(w.frames8()[0])
hh, ww = f.shape[:2]
phases = [0, math.pi / 2, math.pi, 3 * math.pi / 2]
SCALE = 8
cols = 4
cw, ch = ww * 2, hh * 2
sheet = Image.new('RGB', (cw * cols, ch), (26, 26, 30))
for i, ph in enumerate(phases):
    base = Image.fromarray(w.compose(f, (26, 26, 30))).resize((cw, ch), Image.LANCZOS)
    d = ImageDraw.Draw(base)
    dx, dy = w.field(hh, ww, ph, legs=True)
    step = 12
    for y in range(6, hh, step):
        for x in range(6, ww, step):
            vx = dx[y, x] * SCALE * 2
            vy = dy[y, x] * SCALE * 2
            if abs(vx) < 0.6 and abs(vy) < 0.6:
                continue
            ox, oy = x * 2, y * 2
            col = (255, 214, 120) if y / hh > 0.72 else (120, 220, 255)
            d.line([ox, oy, ox + vx, oy + vy], fill=col, width=2)
            d.ellipse([ox + vx - 2, oy + vy - 2, ox + vx + 2, oy + vy + 2], fill=col)
    d.text((8, 8), f'{["0", "π/2", "π", "3π/2"][i]} 黄=膝下分腿 蓝=骨盆摆', fill=(230, 230, 230))
    sheet.paste(base, (i * cw, 0))
p = os.path.join(OUT, '骨链分腿_位移场箭头图.png')
sheet.save(p)
print('RENDER', p, sheet.size)
