# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
import os
B = r"F:\Daodao\形象\Blender练习_20261222"
DEER = os.path.join(B, "灵兽鹿"); TING = os.path.join(B, "亭子"); V5 = os.path.join(B, "mpfb_v5")
try: FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 34)
except Exception: FONT = ImageFont.load_default()

def sheet(out, items, H=820, label=True):
    ims = []
    for p in items:
        im = Image.open(p).convert("RGB"); w = int(im.width * H / im.height); ims.append(im.resize((w, H), Image.LANCZOS))
    W = sum(i.width for i in ims)
    canvas = Image.new("RGB", (W, H), (30, 30, 30)); x = 0
    for im in ims: canvas.paste(im, (x, 0)); x += im.width
    canvas.save(out); print("OK", os.path.basename(out), canvas.size)

sheet(os.path.join(DEER, "灵鹿_四视图.png"), [os.path.join(DEER, f"deer_{k}.png") for k in ("front", "34", "side", "face")], H=760)
sheet(os.path.join(TING, "亭子_四视图.png"), [os.path.join(TING, f"ting_{k}.png") for k in ("front", "34", "roof", "detail")], H=760)

# 人物 / 动物 / 建筑 总览三联
items = [(os.path.join(V5, "v5_front.png"), "人物 · MPFB 专业人体"), (os.path.join(DEER, "deer_34.png"), "动物 · 梅花灵鹿"), (os.path.join(TING, "ting_34.png"), "建筑 · 四角攒尖亭")]
H = 860; ims = []
for p, _ in items:
    im = Image.open(p).convert("RGB"); ims.append(im.resize((int(im.width * H / im.height), H), Image.LANCZOS))
W = sum(i.width for i in ims) + 20
canvas = Image.new("RGB", (W, H + 84), (24, 26, 30)); x = 0; d = ImageDraw.Draw(canvas)
for im, (_, t) in zip(ims, items):
    canvas.paste(im, (x, 80)); d.text((x + 22, 20), t, font=FONT, fill=(240, 240, 240)); x += im.width
canvas.save(os.path.join(B, "专业工具_人物动物建筑.png")); print("OK 总览", canvas.size)