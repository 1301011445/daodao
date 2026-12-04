# -*- coding: utf-8 -*-
"""笑帧判据（2026-12-04）——「笑要动」不是写了代码就算，得有 4 帧真图且嘴真的在动。

查四件事：
  C1 帧齐：happy + laugh2/3/4 在 _bundle、src/_expr、运行 _expr 三处都在
  C2 同画布：四帧尺寸与 happy 完全一致（渲染侧是按同一个框画的）
  C3 剪影不动：四帧 alpha 轮廓 bbox 与 happy 相差 ≤1px（只准换五官）
  C4 嘴在动：happy→laugh3 在下半张脸的椭圆区里平均色差 ≥3（0 就是根本没张嘴）

末行固定输出 LAUGH|sp=n|pass=|fail=|PASS/FAIL。
"""
import os
import numpy as np
from PIL import Image

BUN = r'F:\Daodao\src\桌面分身\_bundle'
SRC = r'F:\Daodao\src\桌面分身\_expr'
RUN = r'F:\Daodao\_expr'
SP = (4, 5, 8, 10)
KEYS = (2, 3, 4)


def mask(im):
    return np.asarray(im.convert('RGBA'))[:, :, 3] >= 128


def bbox(m):
    ys, xs = np.where(m)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def mouth_delta(a, b):
    """头部区：从头顶往下 22% 身高（全身图里嘴就在这一段），整幅宽一起比。
    剪影已由 C3 保证不动，所以这一段里唯一会变的就是五官。"""
    m = mask(a)
    x0, y0, x1, y1 = bbox(m)
    h = y1 - y0 + 1
    t, d = y0, min(y1 + 1, y0 + int(h * 0.22))
    bandm = m[t:d, :]
    xs = np.where(bandm)[1]
    if xs.size == 0:
        return 0.0
    l, r = int(xs.min()), int(xs.max()) + 1      # 只比头部那几列，别让空白把均值稀释
    A = np.asarray(a.convert('RGB'))[t:d, l:r].astype(np.int16)
    B = np.asarray(b.convert('RGB'))[t:d, l:r].astype(np.int16)
    if A.size == 0 or A.shape != B.shape:
        return 0.0
    dif = np.abs(A - B).max(axis=2)              # 逐像素取通道最大差，嘴由肤色变暗红会跳得很明显
    return float(np.percentile(dif, 99.5))       # 嘴只占很小一块，用均值会被头发稀释，看前 0.5% 的强差


def main():
    npass = nfail = 0
    for sp in SP:
        happy = os.path.join(BUN, 'expr_%d_happy.png' % sp)
        if not os.path.exists(happy):
            print('sp%d 缺 happy，跳过' % sp)
            nfail += 1
            continue
        base = Image.open(happy).convert('RGBA')
        bm = bbox(mask(base))
        ok = True
        for n in KEYS:
            p1 = os.path.join(BUN, 'expr_%d_laugh%d.png' % (sp, n))
            p2 = os.path.join(SRC, 'laugh%d_%d.png' % (n, sp))
            p3 = os.path.join(RUN, 'laugh%d_%d.png' % (n, sp))
            for p in (p1, p2, p3):
                if not os.path.exists(p):
                    print('  FAIL sp%d laugh%d 缺 %s' % (sp, n, p))
                    ok = False
            if not os.path.exists(p1):
                continue
            im = Image.open(p1).convert('RGBA')
            if im.size != base.size:
                print('  FAIL sp%d laugh%d 画布 %s != %s' % (sp, n, im.size, base.size))
                ok = False
            fb = bbox(mask(im))
            if max(abs(fb[i] - bm[i]) for i in range(4)) > 1:
                print('  FAIL sp%d laugh%d 剪影漂 %s vs %s' % (sp, n, fb, bm))
                ok = False
        d3 = 0.0
        p3 = os.path.join(BUN, 'expr_%d_laugh3.png' % sp)
        if os.path.exists(p3):
            d3 = mouth_delta(base, Image.open(p3).convert('RGBA'))
            if d3 < 20.0:
                print('  FAIL sp%d 嘴没动：头部强差 %.1f < 20' % (sp, d3))
                ok = False
        if ok:
            npass += 1
            print('sp%-2d PASS 四帧齐、同画布、剪影不动、头部强差 %.1f' % (sp, d3))
        else:
            nfail += 1
    print('LAUGH|sp=%d|pass=%d|fail=%d|%s' % (len(SP), npass, nfail, 'PASS' if nfail == 0 else 'FAIL'))
    return 0 if nfail == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())

