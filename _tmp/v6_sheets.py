# -*- coding: utf-8 -*-
"""2026-12-31 少年 v6 拼图：四视图 / 姿态图 / v5-v6 对比图。"""
import os
from PIL import Image, ImageDraw, ImageFont

D = r"F:\Daodao\形象\少年v6_20261231"
V5 = r"F:\Daodao\形象\Blender练习_20261222\mpfb_少年v5"
FONT = r"C:\Windows\Fonts\msyh.ttc"
GOLD = (212, 175, 95)
BG = (24, 26, 31)
FG = (238, 238, 240)


def font(sz):
    try:
        return ImageFont.truetype(FONT, sz)
    except Exception:
        return ImageFont.load_default()


# 1) 四视图
tags = ["v6_front.png", "v6_34.png", "v6_side.png", "v6_back.png"]
ims = [Image.open(os.path.join(D, t)).convert("RGB") for t in tags]
w, h = ims[0].size
sheet = Image.new("RGB", (w * 4, h), (40, 42, 46))
for i, im in enumerate(ims):
    sheet.paste(im.resize((w, h)), (i * w, 0))
sheet.save(os.path.join(D, "v6_四视图.png"))
print("四视图", sheet.size)

# 2) 姿态图
poses = [("v6_pose_1_stand.png", "站立"), ("v6_pose_2_wave.png", "挥手"),
         ("v6_pose_3_stride.png", "迈步"), ("v6_pose_4_jump.png", "跃起")]
ims = [Image.open(os.path.join(D, t)).convert("RGB") for t, _ in poses]
w, h = ims[0].size
top = 54
sheet = Image.new("RGB", (w * 4, h + top), BG)
dr = ImageDraw.Draw(sheet)
f = font(30)
for i, (im, (_, label)) in enumerate(zip(ims, poses)):
    sheet.paste(im, (i * w, top))
    dr.rectangle([i * w + 18, 10, i * w + 18 + 108, 46], fill=BG, outline=GOLD, width=2)
    dr.text((i * w + 30, 14), label, font=f, fill=FG)
    dr.line([i * w, top, i * w, top + h], fill=BG, width=2)
sheet.save(os.path.join(D, "v6_姿态图.png"))
print("姿态图", sheet.size)

# 3) v5 vs v6 对比（两行：上 v5，下 v6；三列：正面 / 3/4 / 面部）
TH = 520
def load(p, th=TH):
    im = Image.open(p).convert("RGB")
    return im.resize((int(round(im.width * th / im.height)), th), Image.LANCZOS)
cols = [
    [os.path.join(V5, "v5_front.png"), os.path.join(V5, "v5_34.png"), os.path.join(V5, "v5_face.png")],
    [os.path.join(D, "v6_front.png"), os.path.join(D, "v6_34.png"), os.path.join(D, "v6_face.png")],
]
rows = [[load(p) for p in r] for r in cols]
colw = [max(rows[0][i].width, rows[1][i].width) for i in range(3)]
pad = 24
pad = 24
cap1 = 44
cap2 = 40
W = pad * 4 + sum(colw)
y1 = cap1
y2 = cap1 + TH + cap2
H = y2 + TH + pad
canvas = Image.new("RGB", (W, H), BG)
for r, y in ((0, y1), (1, y2)):
    x = pad
    for c in range(3):
        im = rows[r][c]
        canvas.paste(im, (x + (colw[c] - im.width) // 2, y))
        x += colw[c] + pad
dr = ImageDraw.Draw(canvas)
f2 = font(22)
dr.text((pad, 10), "v5 (2026-12-23)  年龄0.36·肌肉0.44·纯色平底·只站姿", font=f2, fill=(170, 172, 180))
dr.text((pad, y1 + TH + 8), "v6 (2026-12-31)  年龄0.64·肌肉0.60·比例0.76·身高约1.82m·环幕四点光·四姿", font=f2, fill=GOLD)
canvas.save(os.path.join(D, "对比_v5_vs_v6.png"))
print("对比图", canvas.size)
