# -*- coding: utf-8 -*-
"""青衫少女（sp13）走路 8 帧：AI 逐帧原图（已抠透明底 c1..c8.png）→ 统一 192×384、体高 342、脚底基线 373。
与 sp12 候选同一规格（BODY_H=342, BASE_Y=373，底留白 10px）。
用法：python3 切帧_青衫少女走路8帧.py <c1..c8目录> <输出目录>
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
    if nw > W - 2:
        print("WARN frame", i, "宽度受限 nw=%d" % nw)
    body = body.resize((nw, BODY_H), Image.LANCZOS)
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cv.paste(body, ((W - nw) // 2, BASE_Y - BODY_H), body)
    cv.save(os.path.join(out, "walk8_13_%d.png" % i))
    strip.paste(cv, ((i - 1) * W, 0))
strip.save(os.path.join(out, "walk8_13.png"))
print("OK 8 frames ->", out)
