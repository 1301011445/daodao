from PIL import Image, ImageDraw
import os, glob
t = r"G:\Tools\blender\assets\thumbs"
fs = sorted(glob.glob(os.path.join(t, "*.png")))
cell = 220
sheet = Image.new("RGB", (cell * 5, (cell + 22) * ((len(fs) + 4) // 5)), (240, 240, 240))
d = ImageDraw.Draw(sheet)
for i, f in enumerate(fs):
    im = Image.open(f).convert("RGB"); im.thumbnail((cell, cell))
    x = (i % 5) * cell; y = (i // 5) * (cell + 22)
    sheet.paste(im, (x + (cell - im.width) // 2, y + 22 + (cell - im.height) // 2))
    d.text((x + 4, y + 4), os.path.basename(f)[:32], fill=(0, 0, 0))
out = os.path.join(t, "_sheet.png"); sheet.save(out); print(out, sheet.size)