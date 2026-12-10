# -*- coding: utf-8 -*-
"""临时：拆看骑乘动效帧 + 生成本机骑姿资产状态面板（用完可删）"""
import os
from PIL import Image, ImageDraw

GIFS = [r"F:\Daodao\骑乘停住动效.gif", r"F:\Daodao\骑乘走路动效.gif", r"F:\Daodao\手机端坐骑走起来.gif"]

for gp in GIFS:
    if not os.path.exists(gp):
        print("missing", gp)
        continue
    im = Image.open(gp)
    n = getattr(im, "n_frames", 1)
    print(os.path.basename(gp), im.size, "frames=", n, "dur=", im.info.get("duration"))
    for i in range(min(3, n)):
        im.seek(i)
        fr = im.convert("RGBA")
        bg = Image.new("RGBA", fr.size, (32, 34, 38, 255))
        bg.alpha_composite(fr)
        out = r"F:\Daodao\_tmp_gifframe_%s_%d.png" % (os.path.basename(gp).split('.')[0], i)
        bg.convert("RGB").save(out)
        print("  ->", out, fr.size)

# 骑姿资产尺寸/透明检查
RD = r"F:\Daodao\形象\骑姿"
for f in sorted(os.listdir(RD)):
    if not f.endswith('.png'):
        continue
    im = Image.open(os.path.join(RD, f)).convert('RGBA')
    a = im.split()[3]
    bbox = a.point(lambda v: 255 if v > 40 else 0).getbbox()
    print("asset %-18s %s bbox=%s" % (f, im.size, bbox))

AD = r"F:\Daodao\src\_apk\assets"
if os.path.isdir(AD):
    for f in sorted(os.listdir(AD)):
        if f.startswith('ride_') and f.endswith('.png'):
            im = Image.open(os.path.join(AD, f)).convert('RGBA')
            print("apk %-14s %s" % (f, im.size))
