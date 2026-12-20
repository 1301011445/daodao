# -*- coding: utf-8 -*-
"""形象域·立绘归一/清晰化（2026-12-20）：高分辨率透明立绘 → 运行时 192×384 规格。
规格与判据 tools/形象/立绘体检判据.py 对齐：体高 362（352–385）、脚底基线 374（372–383）、水平居中（±6px）、四边留白（边 alpha ≤16）、清晰度 lap≥25。
用法：
  python3 归一立绘.py --src <高分辨率透明PNG> --out <192x384.png>
  python3 归一立绘.py --src <已有192x384.png> --out <192x384.png> --sharpen 110   # 不清动构图，只对 RGB 做 USM（alpha 不变）
"""
import sys
import numpy as np
from PIL import Image, ImageFilter

W, H, BODY, BASE, MAXW = 192, 384, 362, 374, 186


def norm(src, out):
    im = Image.open(src).convert("RGBA")
    a = np.asarray(im)
    ys, xs = np.where(a[..., 3] >= 200)
    box = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    cr = im.crop(box)
    s = BODY / float(cr.height)
    nw = int(round(cr.width * s))
    if nw > MAXW:  # 太宽：以宽度为准等比缩，保持居中（体高会记日志，可能不过 H3）
        s2 = MAXW / float(cr.width)
        nw = MAXW
        nh = int(round(cr.height * s2))
        print("WARN 宽度受限：体高按宽度缩放为 %d（<352 则 H3 不过，需重画更收拢的构图）" % nh)
    else:
        nh = BODY
    cr = cr.resize((nw, nh), Image.LANCZOS)
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cv.paste(cr, ((W - nw) // 2, BASE - nh), cr)
    cv.save(out)
    print("NORM %s → %s  %dx%d 体高=%d 底=%d" % (src, out, nw, nh, nh, BASE))


def sharpen(src, out, pct):
    im = Image.open(src).convert("RGBA")
    r, g, b, al = im.split()
    rgb = Image.merge("RGB", (r, g, b)).filter(ImageFilter.UnsharpMask(radius=0.8, percent=pct, threshold=1))
    Image.merge("RGBA", (*rgb.split(), al)).save(out)
    print("SHARP pct=%d → %s" % (pct, out))


if __name__ == "__main__":
    a = sys.argv[1:]
    src = a[a.index("--src") + 1]
    out = a[a.index("--out") + 1]
    if "--sharpen" in a:
        sharpen(src, out, int(a[a.index("--sharpen") + 1]))
    else:
        norm(src, out)
