# 程序版本：v1.0 | 2026-12-05 | 单张立绘任意区域网格图（绝对像素坐标），读嘴位用
# 用法：python -X utf8 脸位网格.py face_10.png 0 0 157 200 6
import os
import sys

from PIL import Image, ImageDraw

SRC = r"F:\Daodao\src\桌面分身\faces_cut5"
OUTDIR = r"F:\Daodao\形象\_reface_1205"

name = sys.argv[1]
x0, y0, x1, y1, k = (int(float(v)) for v in sys.argv[2:7])
im = Image.open(os.path.join(SRC, name)).convert("RGB")
c = im.crop((x0, y0, x1, y1))
c = c.resize((c.width * k, c.height * k), Image.LANCZOS)
d = ImageDraw.Draw(c)
step = 10
for x in range(x0 - x0 % step, x1 + 1, step):
    px = (x - x0) * k
    if px < 0 or px >= c.width:
        continue
    d.line([(px, 0), (px, c.height)], fill=(255, 0, 0) if x % 50 == 0 else (0, 255, 255), width=1)
    d.text((px + 2, 1), str(x), fill=(255, 255, 0))
for y in range(y0 - y0 % step, y1 + 1, step):
    py = (y - y0) * k
    if py < 0 or py >= c.height:
        continue
    d.line([(0, py), (c.width, py)], fill=(255, 0, 0) if y % 50 == 0 else (0, 255, 255), width=1)
    d.text((1, py + 1), str(y), fill=(255, 255, 0))
out = os.path.join(OUTDIR, "脸位网格_%s.png" % os.path.splitext(name)[0])
c.save(out)
print("网格图：%s (%dx%d) 区域 x%d-%d y%d-%d" % (out, c.width, c.height, x0, x1, y0, y1))
