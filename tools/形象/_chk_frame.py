# -*- coding: utf-8 -*-
"""对比 dump 帧与素材帧：内容高、底留白、平均亮度（区分深浅衣服）"""
import sys, os
from PIL import Image


def stat(p):
    im = Image.open(p).convert("RGBA")
    w, h = im.size
    px = im.load()
    rows = {}
    tot = 0.0
    n = 0
    for y in range(h):
        c = 0
        for x in range(w):
            r, g, b, a = px[x, y]
            if a > 40:
                c += 1
                tot += (r * 0.299 + g * 0.587 + b * 0.114)
                n += 1
        if c:
            rows[y] = c
    if not rows:
        return (w, h, 0, 0, 0, 0)
    top, bot = min(rows), max(rows)
    return (w, h, bot - top + 1, h - 1 - bot, (tot / n if n else 0), n)


def main():
    for p in sys.argv[1:]:
        w, h, ch, pad, lum, n = stat(p)
        print("%-26s %dx%d 内容高=%3d 底留白=%2d 平均亮度=%5.1f 像素=%d"
              % (os.path.basename(p), w, h, ch, pad, lum, n))


if __name__ == "__main__":
    main()
