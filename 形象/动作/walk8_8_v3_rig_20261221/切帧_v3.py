# -*- coding: utf-8 -*-
"""银发剑客（sp8）侧身朝右走路 8 帧 v2（半周期镜像拼合）：抠底 PNG c1..c8 → 192×384、体高 342、脚底基线 373。
超宽帧按最大宽度 W-2=190 等比缩小（不拉伸），脚底仍贴基线。
用法：python3 切帧_银发剑客走路8帧_v2.py <c1..c8目录> <输出目录>
"""
import os, sys
import numpy as np
from PIL import Image
W, H, BODY_H, BASE_Y = 192, 384, 342, 373
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
strip = Image.new("RGBA", (1536, 384), (0, 0, 0, 0))
for i in range(1, 9):
    im = Image.open(os.path.join(src, "c%d.png" % i)).convert("RGBA")
    a = np.asarray(im); ys, xs = np.where(a[..., 3] >= 128)
    box = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    body = im.crop(box)
    nw = int(round(body.width * BODY_H / float(body.height)))
    nh = BODY_H
    if nw > W - 2:
        print("NOTE frame", i, "宽度受限 nw=%d -> %d（等比收）" % (nw, W - 2))
        nh = int(round(body.height * (W - 2) / float(body.width)))
        nw = W - 2
    body = body.resize((nw, nh), Image.LANCZOS)
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cv.paste(body, ((W - nw) // 2, BASE_Y - nh), body)
    cv.save(os.path.join(out, "walk8_8_%d.png" % i))
    strip.paste(cv, ((i - 1) * W, 0))
strip.save(os.path.join(out, "walk8_8.png"))
print("OK 8 frames ->", out)
