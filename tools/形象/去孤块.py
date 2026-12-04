# -*- coding: utf-8 -*-
"""去孤块（2026-12-04）——抠底后可能剩下一两根「背景没挖干净」的黑色竖条，它们与人物不连通。

取 alpha>128 的连通块，只留最大的那一块（人物+法杖通常是同一块），其余全部清掉。

用法：python 去孤块.py --in <png> --out <png> [--keep 1]
"""
import argparse, os
from collections import deque
import numpy as np
from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--in', dest='inp', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--keep', type=int, default=1)
    a = ap.parse_args()

    im = Image.open(a.inp).convert('RGBA')
    arr = np.asarray(im).copy()
    m = arr[:, :, 3] > 128
    h, w = m.shape
    lab = np.zeros((h, w), dtype=np.int32)
    cur = 0
    sizes = []
    for y in range(h):
        for x in range(w):
            if m[y, x] and lab[y, x] == 0:
                cur += 1
                dq = deque([(y, x)])
                lab[y, x] = cur
                n = 0
                while dq:
                    cy, cx = dq.popleft(); n += 1
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and m[ny, nx] and lab[ny, nx] == 0:
                            lab[ny, nx] = cur; dq.append((ny, nx))
                sizes.append((n, cur))
    if not sizes:
        print('EMPTY|%s' % os.path.basename(a.inp)); return 1
    sizes.sort(reverse=True)
    keep = set(c for _, c in sizes[:a.keep])
    drop = (lab > 0) & (~np.isin(lab, list(keep)))
    arr[drop, 3] = 0
    Image.fromarray(arr, 'RGBA').save(a.out)
    print('BLOB|%s|块 %d 个，最大 %d px，清掉 %d px'
          % (os.path.basename(a.out), cur, sizes[0][0], int(drop.sum())))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
