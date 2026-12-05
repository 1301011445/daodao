# -*- coding: utf-8 -*-
"""表情对齐判据（2026-12-04）——换表情不许跳：同一形象四张表情必须与立绘同画布、同高、同底、同脚心。

判的是运行时会真正加载的那一份：`src\\桌面分身\\_expr\\<key>_<sp>.png`（渲染侧先看这里，再回落内嵌图）。
门槛与 pet.cs 的护栏同源，另加两条更细的：脚心 ≤2px、底边 ≤1px —— 护栏只拦「像不像同一个人」，
这里拦「换上去抖不抖」。

用法：E:\\Python313\\python.exe -X utf8 F:\\Daodao\\tools\\形象\\表情对齐判据.py
末行：EXPRALIGN|sp=..|pass=..|fail=..|skip=..
"""
import os, sys
import numpy as np
from PIL import Image

ROOT = r'F:\Daodao\src\桌面分身'
BUN = os.path.join(ROOT, '_bundle')
# 2026-12-05：渲染侧先读 AppDir()\_expr（=F:\Daodao\_expr），那里才是运行时会加载的那一份；
# src\桌面分身\_expr 只是打包用的暂存，旧图不更新会让判据 PASS 而屏幕上是旧脸。
EXPR = r'F:\Daodao\_expr' if os.path.isdir(r'F:\Daodao\_expr') else os.path.join(ROOT, '_expr')
KEYS = ('happy', 'sad', 'angry', 'sleep')
# 与 pet.cs 的 exprOk 保持一致：只有这几只开了表情
ENABLED = [4, 5, 8, 9, 10]
# sp8 剑客 2026-12-04 补齐：不再整身重画，改为「从立绘画布裁头 → 只改五官 → 贴回原坐标」，
# 剪影与立绘逐像素一致，整框宽差归零，渲染侧护栏自然放行（剑角度不影响任何东西）。
PENDING = {}
TH = 128


def bbox(m):
    ys, xs = np.where(m)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def feet_center(m, frac=0.08):
    x0, y0, x1, y1 = bbox(m)
    h = y1 - y0 + 1
    band = m[max(y0, y1 - max(2, int(h * frac))):y1 + 1, :]
    xs = np.where(band)[1]
    return float(xs.mean()) if xs.size else (x0 + x1) / 2.0


def main():
    npass = nfail = nskip = 0
    for sp in ENABLED:
        base_p = os.path.join(BUN, 'face_%d.png' % sp)
        if not os.path.exists(base_p):
            print('sp%-2d 立绘缺，跳过' % sp); nskip += 1; continue
        base = Image.open(base_p).convert('RGBA')
        bm = np.asarray(base)[:, :, 3] >= TH
        bx0, by0, bx1, by1 = bbox(bm)
        bH, bW = by1 - by0 + 1, bx1 - bx0 + 1
        bfeet = feet_center(bm)
        for k in KEYS:
            p = os.path.join(EXPR, '%s_%d.png' % (k, sp))
            if not os.path.exists(p):
                print('sp%-2d %-5s 缺图' % (sp, k)); nskip += 1; continue
            im = Image.open(p).convert('RGBA')
            bad = []
            if im.size != base.size:
                bad.append('画布 %dx%d≠%dx%d' % (im.size[0], im.size[1], base.size[0], base.size[1]))
            m = np.asarray(im)[:, :, 3] >= TH
            ox0, oy0, ox1, oy1 = bbox(m)
            oH, oW = oy1 - oy0 + 1, ox1 - ox0 + 1
            dH = abs(oH - bH) / float(bH) * 100
            dW = abs(oW - bW) / float(bW) * 100
            dF = feet_center(m) - bfeet
            dB = oy1 - by1
            if dH > 6: bad.append('高差%.1f%%' % dH)
            if dW > 15: bad.append('宽差%.1f%%' % dW)
            if abs(dF) > 2: bad.append('脚心%+.1fpx' % dF)
            if abs(dB) > 1: bad.append('底%+dpx' % dB)
            if bad:
                print('sp%-2d %-5s FAIL %s' % (sp, k, '、'.join(bad))); nfail += 1
            else:
                print('sp%-2d %-5s PASS 高差%.1f%% 宽差%.1f%% 脚心%+.1fpx' % (sp, k, dH, dW, dF)); npass += 1
    print('EXPRALIGN|sp=%d|pass=%d|fail=%d|skip=%d|%s'
          % (len(ENABLED), npass, nfail, nskip, 'PASS' if nfail == 0 else 'FAIL'))
    return 0 if nfail == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())
