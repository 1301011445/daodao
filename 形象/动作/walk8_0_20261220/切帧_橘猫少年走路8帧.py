# -*- coding: utf-8 -*-
"""橘猫少年（sp0）走路 8 帧：把既有 1536×384 总条带 walk8_0.png 无损切为 8 张 192×384 RGBA 单帧。
与切片_走路表.py 同规格；不改像素，只切格。用法：python3 切帧_橘猫少年走路8帧.py <walk8_0.png> <输出目录>
"""
import os, sys
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
im = Image.open(src).convert("RGBA")
W, H = im.size
assert (W, H) == (1536, 384), (W, H)
for i in range(8):
    fr = im.crop((i * 192, 0, (i + 1) * 192, 384))
    fr.save(os.path.join(out, "walk8_0_%d.png" % (i + 1)))
# 复核版条带（由 8 帧重新拼回，应与原条带逐像素一致）
strip = Image.new("RGBA", (1536, 384), (0, 0, 0, 0))
for i in range(8):
    strip.paste(Image.open(os.path.join(out, "walk8_0_%d.png" % (i + 1))), (i * 192, 0))
strip.save(os.path.join(out, "walk8_0.png"))
print("OK 8 frames ->", out)
