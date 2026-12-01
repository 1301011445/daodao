"""把 --dumpexpr 出的表情帧拼成一张对比图，供肉眼验收（2026-12-01）。"""
import os
from PIL import Image, ImageDraw, ImageFont

D = r"F:\Daodao"
rows = [["happy", "angry", "sad", "plain", "sleep"],
        ["laugh0", "laugh1", "laugh2", "laugh3", "laugh4", "laugh5"]]
imgs = [[Image.open(os.path.join(D, "exprcheck_%s.png" % n)).convert("RGBA") for n in row]
        for row in rows]

cw, ch, pad, lab = 380, 235, 8, 26
cols = max(len(r) for r in rows)
W, H = cols * cw, len(rows) * (ch + lab) + pad
canvas = Image.new("RGB", (W, H), (246, 244, 240))
dr = ImageDraw.Draw(canvas)
try:
    f = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 20)
except Exception:
    f = ImageFont.load_default()

for ri, row in enumerate(rows):
    y = ri * (ch + lab)
    for ci, n in enumerate(row):
        x = ci * cw
        canvas.paste(Image.new("RGB", (cw, ch), (255, 255, 255)), (x, y + lab))
        img = imgs[ri][ci]
        canvas.paste(img, (x + (cw - img.width) // 2, y + lab + (ch - img.height) // 2), img)
        dr.text((x + 8, y + 3), n, fill=(60, 60, 60), font=f)

out = os.path.join(D, "形象", "表情自检_20261201.png")
canvas.save(out)
print("已出", out, canvas.size)
