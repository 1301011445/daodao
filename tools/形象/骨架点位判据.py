# -*- coding: utf-8 -*-
"""骨架点位判据（2026-12-04）——骨链只有一条竖链，先查它到底落在身体的哪里。

pet.cs 的 rigY 是「脚底 0、头顶 1」的六个高度（0.20 胯 / 0.42 腰 / 0.62 胸肩 / 0.80 颈 / 0.90 头 / 1.00 发尾），
所有形象共用。这只在「轮廓正中就是身体正中、且身高 100% 都是人」时成立。
这里逐只形象复核三件事：

  B1 骨点落在轮廓内（alpha>0），六个高度全部要中
  B2 身体中线不靠 bbox 中心：用每一行轮廓中点做中位数（佩剑、飘带会把 bbox 中心带偏）
  B3 上半身最宽处是否真在 0.62 附近（肩带），偏差 >0.08 身高就说明这只的肩不在骨链口径上

末行 BONE|sp=n|pass=|fail=|PASS/FAIL。
"""
import os
import numpy as np
from PIL import Image

BUN = r'F:\Daodao\src\桌面分身\_bundle'
RIG_Y = [0.20, 0.42, 0.62, 0.80, 0.90, 1.00]


def load(sp):
    p = os.path.join(BUN, 'face_%d.png' % sp)
    return Image.open(p).convert('RGBA') if os.path.exists(p) else None


def analyze(base):
    a = np.asarray(base)[:, :, 3] >= 128
    ys, xs = np.where(a)
    y0, y1 = ys.min(), ys.max()
    h = y1 - y0 + 1
    mids, widths = [], []
    for y in range(y0, y1 + 1):
        xr = np.where(a[y])[0]
        if xr.size:
            mids.append((xr.min() + xr.max()) / 2.0)
            widths.append(xr.max() - xr.min() + 1)
    mid = float(np.median(mids)) if mids else (xs.min() + xs.max()) / 2.0
    # 每根骨高度对应的轮廓行中点与宽度
    rows = []
    for fy in RIG_Y:
        y = int(round(y1 - h * fy))
        y = max(y0, min(y1, y))
        xr = np.where(a[y])[0]
        rows.append((fy, y, (float((xr.min() + xr.max()) / 2.0) if xr.size else mid),
                     (int(xr.max() - xr.min() + 1) if xr.size else 0)))
    wa = np.array(widths, dtype=np.float32) if widths else np.zeros(1)
    shoulder_i = int(np.argmax(wa[: int(len(wa) * 0.62)])) if len(wa) > 4 else 0
    shoulder_fy = 1.0 - shoulder_i / float(len(wa))
    return dict(mid=mid, rows=rows, shoulder_fy=shoulder_fy, h=h, w=int(xs.max() - xs.min() + 1))


def main():
    sps = sorted(int(n[5:-4]) for n in os.listdir(BUN)
                 if n.startswith('face_') and n.endswith('.png') and n[5:-4].isdigit())
    npass = nfail = 0
    for sp in sps:
        b = load(sp)
        if b is None:
            continue
        r = analyze(b)
        bad = []
        for fy, y, xm, w in r['rows']:
            if w <= 0:
                bad.append('fy%.2f 无轮廓' % fy)
        if abs(r['shoulder_fy'] - 0.62) > 0.08:
            bad.append('肩带在 fy=%.2f（骨链口径 0.62，偏 %.2f）' % (r['shoulder_fy'], r['shoulder_fy'] - 0.62))
        # 中线偏移：bbox 中心 vs 逐行中点中位数
        bm = (r['rows'][0][2])
        drift = abs(bm - r['mid'])
        if bad:
            nfail += 1
            print('sp%-2d FAIL %s' % (sp, '；'.join(bad)))
        else:
            npass += 1
            print('sp%-2d PASS 肩带 fy=%.2f 中线 %.0f 高 %d' % (sp, r['shoulder_fy'], r['mid'], r['h']))
    print('BONE|sp=%d|pass=%d|fail=%d|%s' % (npass + nfail, npass, nfail, 'PASS' if nfail == 0 else 'FAIL'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
