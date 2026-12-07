# -*- coding: utf-8 -*-
"""把 _bundle 里的走路表 walk8_<sp>.png（8 格×192×384）切成 walk8_<sp>_1..8.png。
只切不缩放：格子本身就是成片画布，脚底线交给 走路帧对齐.py 统一。
用法：python -X utf8 切走路表.py 6 7
"""
import os, sys, shutil
from PIL import Image

BUN = r"F:\Daodao\src\桌面分身\_bundle"
A = r"F:\Daodao\src\_apk\assets"
BAK = r"F:\Daodao\_bak\sheet_20261207"
W, H = 192, 384

os.makedirs(BAK, exist_ok=True)
for sp in sys.argv[1:] or ["6", "7"]:
    sheet = os.path.join(BUN, "walk8_%s.png" % sp)
    if not os.path.exists(sheet):
        print("SKIP sp%s 没有走路表" % sp)
        continue
    im = Image.open(sheet).convert("RGBA")
    if im.size != (W * 8, H):
        print("SKIP sp%s 尺寸 %s 不是 8x192x384" % (sp, im.size))
        continue
    shutil.copy2(sheet, os.path.join(BAK, "walk8_%s.png" % sp))
    for i in range(8):
        f = im.crop((i * W, 0, (i + 1) * W, H))
        for d in (BUN, A):
            f.save(os.path.join(d, "walk8_%s_%d.png" % (sp, i + 1)))
    print("sp%s：8 帧已写入 _bundle 与 assets" % sp)
