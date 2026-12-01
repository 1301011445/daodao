"""把 _bundle 里被当作表情用的几张立绘拼一排，看它们的角度/体型是否一致。"""
import os
from PIL import Image, ImageDraw, ImageFont

D = r"F:\Daodao\src\桌面分身\_bundle"
idx = [8, 4, 5, 9, 10]
ims = []
for i in idx:
    p = os.path.join(D, "face_%d.png" % i)
    ims.append((i, Image.open(p).convert("RGBA")))

h = max(im.height for _, im in ims)
lab = 26
W = sum(im.width for _, im in ims)
canvas = Image.new("RGB", (W, h + lab), (246, 244, 240))
dr = ImageDraw.Draw(canvas)
try:
    f = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 20)
except Exception:
    f = ImageFont.load_default()
x = 0
for i, im in ims:
    canvas.paste(im, (x, lab), im)
    dr.text((x + 6, 2), "face_%d" % i, fill=(60, 60, 60), font=f)
    x += im.width
out = r"F:\Daodao\形象\表情立绘_角度对比.png"
canvas.save(out)
print("已出", out, canvas.size)
