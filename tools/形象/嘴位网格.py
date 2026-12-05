# 程序版本：v1.1 | 2026-12-05 | 脸框坐标网格图，人工读嘴位（Q-226 口型层）
# 用法：python -X utf8 嘴位网格.py 7 8 9 10 11
import os
import sys

from PIL import Image, ImageDraw

SRC = r"F:\Daodao\src\桌面分身\faces_cut5"
OUTDIR = r"F:\Daodao\形象\_reface_1205"

FAX = [0.485, 0.492, 0.50, 0.492, 0.50, 0.50, 0.486, 0.498, 0.44, 0.50, 0.51, 0.50]
FAY = [0.250, 0.276, 0.215, 0.266, 0.203, 0.179, 0.219, 0.285, 0.255, 0.430, 0.254, 0.258]
FAW = [0.40, 0.42, 0.46, 0.52, 0.52, 0.42, 0.30, 0.38, 0.26, 0.24, 0.24, 0.44]


def tile(sp, k=6):
    im = Image.open(os.path.join(SRC, "face_%d.png" % sp)).convert("RGB")
    w, h = im.size
    r = FAW[sp] * w / 2.0
    cx, cy = FAX[sp] * w, FAY[sp] * h
    box = (int(cx - r), int(cy - r), int(cx + r), int(cy + r))
    c = im.crop(box).resize((int(2 * r * k), int(2 * r * k)), Image.LANCZOS)
    d = ImageDraw.Draw(c)
    W, H = c.size
    for i in range(11):
        x = W * i / 10.0
        y = H * i / 10.0
        d.line([(x, 0), (x, H)], fill=(0, 255, 255) if i % 5 else (255, 0, 0), width=1)
        d.line([(0, y), (W, y)], fill=(0, 255, 255) if i % 5 else (255, 0, 0), width=1)
        d.text((x + 2, 2), "%.1f" % (i / 10.0), fill=(255, 255, 0))
        d.text((2, y + 1), "%.1f" % (i / 10.0), fill=(255, 255, 0))
    d.text((W // 2 - 10, H - 14), "SP%d" % sp, fill=(255, 80, 80))
    return c


sp_list = [int(x) for x in sys.argv[1:]] or [7, 8, 9, 10, 11]
tiles = [tile(s) for s in sp_list]
cw = max(t.width for t in tiles)
ch = max(t.height for t in tiles)
cols = 3
rows = (len(tiles) + cols - 1) // cols
sheet = Image.new("RGB", (cw * cols, ch * rows), (20, 20, 24))
for i, t in enumerate(tiles):
    sheet.paste(t, ((i % cols) * cw, (i // cols) * ch))
out = os.path.join(OUTDIR, "嘴位网格_人形.png")
sheet.save(out)
print("网格图：%s (%dx%d) 含 %s" % (out, sheet.width, sheet.height, sp_list))
