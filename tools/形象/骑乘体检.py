# 程序版本：v1.0 | 2026-12-14 | 骑乘渲染体检（骑乘帧 vs 站立帧）
# -*- coding: utf-8 -*-
"""骑乘「骑好了没有」的量化判据

背景：融合图（ridef_*）里人+马是一整张。按站立人高塞进 380×235 的窗口时，
人马整张只有站立一个人的高度（实测 sp12 骑 179 / 站 180 = 0.99），人只剩一半，
看上去「人缩小了、骑在小马背上」。改为骑乘时窗口/画布切到 380×356（RIDE_H）。

判据（对 exe --dump 出的 selfcheck_ride<k>_0.png 与 selfcheck_face<k>.png 比对）：
  K1 骑乘画面尺寸 = 380×356
  K2 骑乘内容高 / 站立内容高 ∈ [1.55, 2.30]（人马整体明显高于一个人）
  K3 骑乘内容底边距 ≤ 8px（马蹄踩在同一条脚底线上，不悬空）
  K4 骑乘左右留白 ≥ 2px（马身不被切）
  K5 骑乘顶部留白 ≥ 1px（人头不被切）

用法：
  E:\\Python313\\python.exe -X utf8 骑乘体检.py
尾行 RIDEHC|checks=N|pass=P|fail=F|PASS/FAIL
"""
import os
import sys

import numpy as np
from PIL import Image

ROOT = r"F:\Daodao"
SP = list(range(14))
NAMES = [l.strip() for l in open(os.path.join(ROOT, r"src\桌面分身\_bundle\names.txt"), encoding="utf-8") if l.strip()]


def bbox(p):
    im = Image.open(p).convert("RGBA")
    a = np.asarray(im)[:, :, 3] > 10
    ys, xs = np.where(a)
    if len(xs) == 0:
        return None, im.size
    return (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())), im.size


def main():
    checks = passed = 0
    fails = []
    for sp in SP:
        fp = os.path.join(ROOT, "selfcheck_face%d.png" % sp)
        rp = os.path.join(ROOT, "selfcheck_ride%d_0.png" % sp)
        if not (os.path.exists(fp) and os.path.exists(rp)):
            fails.append((sp, "缺证据图 face/ride")); continue
        sb, ss = bbox(fp)
        rb, rs = bbox(rp)
        hs = sb[3] - sb[1] + 1
        hr = rb[3] - rb[1] + 1
        ratio = hr / float(hs)
        bottom = rs[1] - rb[3] - 1
        left = rb[0]
        right = rs[0] - rb[2] - 1
        top = rb[1]
        bad = []
        checks += 1
        if rs != (380, 356):
            bad.append("K1 画面%dx%d" % rs)
        if not (1.55 <= ratio <= 2.30):
            bad.append("K2 骑/站=%.2f" % ratio)
        if bottom > 8:
            bad.append("K3 底距%d" % bottom)
        if min(left, right) < 2:
            bad.append("K4 左右留白 %d/%d" % (left, right))
        if top < 1:
            bad.append("K5 顶部切头 %d" % top)
        if bad:
            fails.append((sp, "; ".join(bad)))
            print("FAIL %2d %-5s %s | 骑%dx%d 高%d 站高%d 底距%d" % (sp, NAMES[sp], "; ".join(bad), rs[0], rs[1], hr, hs, bottom))
        else:
            passed += 1
            print("ok   %2d %-5s 骑/站=%.2f 底距%d 左右%d/%d 顶%d" % (sp, NAMES[sp], ratio, bottom, left, right, top))
    print("RIDEHC|checks=%d|pass=%d|fail=%d|%s" % (len(SP), passed, len(fails), "PASS" if not fails else "FAIL"))
    for sp, why in fails:
        print("  - sp%d: %s" % (sp, why))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())