# -*- coding: utf-8 -*-
"""骑乘跨坐判据 PC v1（2026-12-10）
不靠肉眼，直接在骑姿资产上量三条：
  R1 中线对齐：坐骨线以下人体质量重心 x 与包围盒中线偏差 ≤ 2.5% 包围盒宽
  R2 双腿分侧：坐骨线以下，包围盒中线左右两侧各要 ≥8% 的可见像素（不是全挤在一侧）
  R3 双脚外扩：坐骨线以下的最左 / 最右延展都 ≥ 0.10×包围盒宽（脚要伸得出去，才谈得上跨坐）
另外打印 座线比例（臀部宽度处）供落鞍复算。
用法：python 骑乘跨坐判据_PC.py
"""
import os
from PIL import Image
import numpy as np

RD = r'F:\Daodao\形象\骑姿'
AD = r'F:\Daodao\src\_apk\assets'


def measure(im):
    a = np.array(im.convert('RGBA'))
    al = a[..., 3]
    vis = al > 40
    ys, xs = np.where(vis)
    if len(xs) == 0:
        return None
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    bw, bh = x1 - x0, y1 - y0
    midx = (x0 + x1) / 2.0
    # 坐骨线：中线附近自上而下第一个断空（同 骑姿入库_v131b）
    band = vis[:, int(x1 - bw * 0.04):int(x0 + bw * 0.04)] if bw > 40 else vis
    band = vis[:, int(midx - bw * 0.04):int(midx + bw * 0.04)]
    filled = band.sum(axis=1) > 0
    seat = y0 + bh * 0.6
    started = False
    for y in range(y0, y1):
        if filled[y]:
            started = True
        elif started and (y - y0) > bh * 0.30:
            seat = y
            break
    lower = vis.copy()
    lower[:int(seat)] = False
    ys2, xs2 = np.where(lower)
    if len(xs2) == 0:
        return dict(bw=bw, bh=bh, seat=(seat - y0) / bh, cx=0, lratio=0, rratio=0,
                    lext=0, rext=0, n=0)
    n = len(xs2)
    cx = xs2.mean()
    lratio = (xs2 < midx).sum() / n
    rratio = (xs2 >= midx).sum() / n
    lext = (midx - xs2.min()) / bw
    rext = (xs2.max() - midx) / bw
    return dict(bw=bw, bh=bh, seat=(seat - y0) / bh, cx=(cx - midx) / bw * 100,
                lratio=lratio, rratio=rratio, lext=lext, rext=rext, n=n)


def judge(name, im):
    m = measure(im)
    if m is None or m['n'] == 0:
        print('%-16s 空图' % name)
        return False
    r1 = abs(m['cx']) <= 2.5
    r2 = m['lratio'] >= 0.08 and m['rratio'] >= 0.08
    r3 = m['lext'] >= 0.10 and m['rext'] >= 0.10
    ok = r1 and r2 and r3
    print('%-16s 座线=%.3f 重心偏=%+.1f%% 左/右像素=%.0f%%/%.0f%% 外扩=%.2f/%.2f -> R1 %s R2 %s R3 %s %s' % (
        name, m['seat'], m['cx'], m['lratio'] * 100, m['rratio'] * 100, m['lext'], m['rext'],
        'OK' if r1 else 'FAIL', 'OK' if r2 else 'FAIL', 'OK' if r3 else 'FAIL',
        'PASS' if ok else 'FAIL'))
    return ok


NAMES = ['橘猫少年', '白兔少女', '狐狸少女', '熊猫少女', '恐龙少女', '企鹅少年', '蓝发少女',
         '黑发少年', '银发剑客', '魔法师少女', '古风少女', '机械少年', '白衫少年', '青衫少女']

res = []
for k, nm in enumerate(NAMES):
    p = os.path.join(RD, '骑姿_%d_原.png' % k)
    if not os.path.exists(p):
        print('缺 %s' % p)
        continue
    res.append(judge('%d %s' % (k, nm), Image.open(p)))

for f, nm in (('骑姿_少女_原.png', '少女定稿'), ('骑姿_少年_原.png', '少年定稿'), ('骑姿_剑客_原.png', '剑客定稿')):
    p = os.path.join(RD, f)
    if os.path.exists(p):
        res.append(judge(nm, Image.open(p)))

print('\n合计 PASS %d/%d' % (sum(1 for r in res if r), len(res)))
