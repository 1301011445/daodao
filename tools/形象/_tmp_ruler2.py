# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw

P = r'F:\Daodao\src\桌面分身\_bundle\ride_8.png'
im = Image.open(P).convert('RGBA')
bb = im.split()[3].getbbox()
c = im.crop(bb)
scale = 2
c = c.resize((c.width * scale, c.height * scale), Image.LANCZOS)
W, H = c.size
canvas = Image.new('RGBA', (W + 90, H + 40), (255, 255, 255, 255))
canvas.alpha_composite(c, (60, 10))
d = ImageDraw.Draw(canvas)
for i in range(0, 21):
    f = i / 20.0
    y = int(10 + H * f)
    d.line([(0, y), (canvas.width, y)], fill=(255, 0, 0, 140))
    d.text((2, y - 11), '%.2f' % f, fill=(0, 0, 0, 255))
canvas.convert('RGB').save(r'F:\Daodao\_bak\ruler_ride8.png')
print('ride8 bbox', bb, 'size', c.size)
