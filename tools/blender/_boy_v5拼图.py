from PIL import Image, ImageDraw
import os
root = r"F:\Daodao\形象\Blender练习_20261222"
v5 = os.path.join(root, "mpfb_少年v5")
def load(name, size=None):
    im = Image.open(os.path.join(v5, name)).convert("RGB")
    return im.resize(size, Image.LANCZOS) if size else im
names = ["v5_front.png", "v5_34.png", "v5_side.png", "v5_back.png"]
ims = [load(n) for n in names]
w, h = ims[0].size
sheet = Image.new("RGB", (w * 4, h), (230, 232, 235))
for i, im in enumerate(ims): sheet.paste(im, (i * w, 0))
out1 = os.path.join(v5, "v5_四视图.png"); sheet.save(out1); print(out1, sheet.size)
old = Image.open(r"F:\Daodao\形象\立绘_少年_20261220\after\少年_站姿_v70_修锯齿.png").convert("RGBA")
bg = Image.new("RGBA", old.size, (235, 236, 240, 255)); bg.alpha_composite(old); old = bg.convert("RGB")
new = load("v5_front.png"); face = load("v5_face.png")
H = 960
def fit(im, h):
    r = h / im.height; return im.resize((int(im.width * r), h), Image.LANCZOS)
a = fit(old, H); b = fit(new, H); c = fit(face, H)
sheet2 = Image.new("RGB", (a.width + b.width + c.width + 40, H + 56), (245, 246, 248))
d = ImageDraw.Draw(sheet2)
sheet2.paste(a, (10, 46)); sheet2.paste(b, (a.width + 20, 46)); sheet2.paste(c, (a.width + b.width + 30, 46))
d.text((10, 14), "BEFORE: 2D runtime sp12 v70", fill=(30, 30, 30))
d.text((a.width + 20, 14), "AFTER: MPFB 3D boy v5", fill=(30, 30, 30))
d.text((a.width + b.width + 30, 14), "AFTER: face close-up", fill=(30, 30, 30))
out2 = os.path.join(v5, "对比_少年立绘vs专业版.png"); sheet2.save(out2); print(out2, sheet2.size)
