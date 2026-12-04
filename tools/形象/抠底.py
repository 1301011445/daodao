# -*- coding: utf-8 -*-
"""抠底（2026-12-04）——生成图常常返回「不透明底」，而且同一张图里既有白底又有一大块黑底。

做法：从四边做 flood fill，把「近白」或「近黑」的连通区当背景挖掉，人物内部的黑（头发暗部、
深色靴子）因为跟边界不连通，不会被误挖。边缘做一个 1px 过渡。

用法：python 抠底.py --in <png> --out <png> [--white 244] [--black 60]
"""
import argparse, os
from collections import deque
import numpy as np
from PIL import Image, ImageFilter


def key_out(inp, outp, white=244, black=60, blur=1.0):
    im = Image.open(inp).convert('RGBA')
    a = np.asarray(im)
    rgb = a[:, :, :3].astype(np.int16)
    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    bg = (mn >= white) | (mx <= black)

    h, w = bg.shape
    seen = np.zeros((h, w), dtype=bool)
    dq = deque()
    for x in range(w):
        for y in (0, h - 1):
            if bg[y, x] and not seen[y, x]:
                seen[y, x] = True; dq.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if bg[y, x] and not seen[y, x]:
                seen[y, x] = True; dq.append((y, x))
    while dq:
        y, x = dq.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and not seen[ny, nx] and bg[ny, nx]:
                seen[ny, nx] = True; dq.append((ny, nx))

    alpha = np.where(seen, 0, 255).astype(np.uint8)
    out = Image.fromarray(np.dstack([a[:, :, :3], alpha]), 'RGBA')
    if blur > 0:
        out.putalpha(out.getchannel('A').filter(ImageFilter.GaussianBlur(blur)))
    out.save(outp)

    m = np.asarray(out)[:, :, 3] > 128
    ys, xs = np.where(m)
    print('KEY|%s|挖掉 %.1f%%|内容 %dx%d'
          % (os.path.basename(outp), 100.0 * seen.mean(),
             xs.max() - xs.min() + 1, ys.max() - ys.min() + 1))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--in', dest='inp', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--white', type=int, default=244)
    ap.add_argument('--black', type=int, default=60)
    a = ap.parse_args()
    return key_out(a.inp, a.out, a.white, a.black)


if __name__ == '__main__':
    raise SystemExit(main())
