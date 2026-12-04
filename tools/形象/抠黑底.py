# -*- coding: utf-8 -*-
"""抠黑底（2026-12-04）——生成图返回的是不透明黑底 PNG（alpha 全 255），直接用会贴出一块黑。

做法：只在「从四边连通的近黑区」里挖洞（flood fill），不按颜色全局删黑——
毛笔、深色靴子、深蓝袍的暗部都在 40 以下，全局删会把人物打出洞来。
边缘再做一个 1px 的抗锯齿过渡。

用法：python 抠黑底.py --in <png> --out <png> [--th 46]
"""
import argparse, os
from collections import deque
import numpy as np
from PIL import Image


def key_out(inp, outp, th=46, blur=1.0):
    im = Image.open(inp).convert('RGBA')
    a = np.asarray(im).astype(np.int16)
    rgb = a[:, :, :3]
    near_black = (rgb[:, :, 0] <= th) & (rgb[:, :, 1] <= th) & (rgb[:, :, 2] <= th)

    h, w = near_black.shape
    seen = np.zeros((h, w), dtype=bool)
    dq = deque()
    for x in range(w):
        for y in (0, h - 1):
            if near_black[y, x] and not seen[y, x]:
                seen[y, x] = True
                dq.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if near_black[y, x] and not seen[y, x]:
                seen[y, x] = True
                dq.append((y, x))
    while dq:
        y, x = dq.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and not seen[ny, nx] and near_black[ny, nx]:
                seen[ny, nx] = True
                dq.append((ny, nx))

    alpha = np.where(seen, 0, 255).astype(np.uint8)
    out = Image.fromarray(np.dstack([a[:, :, :3].astype(np.uint8), alpha]), 'RGBA')
    if blur > 0:
        from PIL import ImageFilter
        al = out.getchannel('A').filter(ImageFilter.GaussianBlur(blur))
        out.putalpha(al)
    out.save(outp)

    m = np.asarray(out)[:, :, 3] > 128
    ys, xs = np.where(m)
    print('KEY|%s|挖掉 %.1f%%|内容 %dx%d|左上(%d,%d)'
          % (os.path.basename(outp), 100.0 * seen.mean(),
             xs.max() - xs.min() + 1, ys.max() - ys.min() + 1, xs.min(), ys.min()))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--in', dest='inp', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--th', type=int, default=46)
    a = ap.parse_args()
    return key_out(a.inp, a.out, a.th)


if __name__ == '__main__':
    raise SystemExit(main())
