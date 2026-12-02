# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw

A = r'F:\Daodao\src\桌面分身\_bundle'
W, H = 380, 235
TH = 533.0
MH = TH * 0.86
MT = -MH * 0.94
BASE = 193  # cy(127)+66

def ruler(name, tag):
    mt = Image.open(A + '\\' + name).convert('RGBA')
    mh = MH
    mw = mh * mt.width / mt.height
    m = mt.resize((int(mw), int(mh)), Image.LANCZOS)
    canvas = Image.new('RGBA', (560, 620), (255, 255, 255, 255))
    x0 = int(280 - mw / 2)
    y0 = int(300 - mh)          # 让整幅都在画内
    canvas.alpha_composite(m, (x0, y0))
    d = ImageDraw.Draw(canvas)
    for f in [0.2, 0.3, 0.35, 0.4, 0.44, 0.5, 0.55, 0.6, 0.65, 0.7]:
        y = int(y0 + mh * f)
        d.line([(0, y), (560, y)], fill=(255, 0, 0, 160), width=1)
        d.text((4, y - 12), '%.2f' % f, fill=(0, 0, 0, 255))
    canvas.convert('RGB').save(r'F:\Daodao\_bak\ruler_' + tag + '.png')
    print(tag, 'mw=%.0f mh=%.0f' % (mw, mh))

for n, t in [('mount_horse.png', 'horse'), ('mount_deer.png', 'deer'), ('mount_cloud.png', 'cloud'), ('mount_crane.png', 'crane')]:
    ruler(n, t)
