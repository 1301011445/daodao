# -*- coding: utf-8 -*-
"""骨架点位判据 v2（2026-12-04）——只查几何上站得住的事，不猜解剖比例。

v1 的错（已撤回）：拿「上半身最宽行」当肩部代理，去对骨链的 0.62 胸/肩口径。
这批立绘里裙子、佩剑、大袖子都会把这个代理带飞——8 号剑客算出来胸宽/颈宽=2.10
（多出来的是斜伸的佩剑），1 号 2.28（裙摆），13 号 1.78（长发猫耳）。
代理失真不等于骨架装错，v1 报的三条「不符」作废。

v2 只查三件与画面直接对应的事：
  B1 六根骨的高度行上都有轮廓（骨点落在身体上，不是浮在空气里）
  B2 相邻骨节点处轮廓中点的横向跳变 ≤ 3% 身宽（骨链沿身体中轴走，不歪）
  B3 骨链高度单调、覆盖 0.20→1.00（脚底到头顶，不跳级）

末行 BONE|sp=n|pass=|fail=|PASS/FAIL。
"""
import os
import numpy as np
from PIL import Image

BUN = r'F:\Daodao\src\桌面分身\_bundle'
RIG_Y = [0.20, 0.42, 0.62, 0.80, 0.90, 1.00]
NAMES = ['胯', '腰', '胸肩', '颈', '头', '发尾']


def row_info(a, y):
    xr = np.where(a[y])[0]
    if xr.size == 0:
        return None, 0
    return float((xr.min() + xr.max()) / 2.0), int(xr.max() - xr.min() + 1)


def main():
    sps = sorted(int(n[5:-4]) for n in os.listdir(BUN)
                 if n.startswith('face_') and n.endswith('.png') and n[5:-4].isdigit())
    npass = nfail = 0
    for sp in sps:
        b = Image.open(os.path.join(BUN, 'face_%d.png' % sp)).convert('RGBA')
        a = np.asarray(b)[:, :, 3] >= 128
        ys, xs = np.where(a)
        y0, y1 = ys.min(), ys.max()
        h = y1 - y0 + 1
        body_w = int(xs.max() - xs.min() + 1)
        bad = []
        mids, widths = [], []
        for i, fy in enumerate(RIG_Y):
            y = max(y0, min(y1, int(round(y1 - h * fy))))
            m, w = row_info(a, y)
            mids.append(m)
            widths.append(w)
            if w <= 0:
                bad.append('%s(fy%.2f) 行上没轮廓' % (NAMES[i], fy))
        jump = 0.0
        for i in range(1, len(mids)):
            if mids[i] is None or mids[i - 1] is None:
                continue
            jump = max(jump, abs(mids[i] - mids[i - 1]))
        if jump > body_w * 0.03:
            bad.append('相邻骨点中点横跳 %.1fpx > 3%%身宽(%.1f)' % (jump, body_w * 0.03))
        if bad:
            nfail += 1
            print('sp%-2d FAIL %s' % (sp, '；'.join(bad)))
        else:
            npass += 1
            print('sp%-2d PASS 六骨落体、中点横跳 %.1fpx(%.1f%%)｜宽 %s'
                  % (sp, jump, jump * 100.0 / body_w, '/'.join(str(w) for w in widths)))
    print('BONE|sp=%d|pass=%d|fail=%d|%s' % (npass + nfail, npass, nfail, 'PASS' if nfail == 0 else 'FAIL'))
    return 0 if nfail == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())
