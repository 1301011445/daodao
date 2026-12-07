# -*- coding: utf-8 -*-
"""骑乘动效判据 v1.0（Q-240）
看 --dump 出的 selfcheck_ride_0/1/2 三帧：停下来骑的时候还有没有动。
判据：三帧内容框顶部/底部至少动 2px，或两两像素差 ≥1.5%（说明画面真的在变，不是同一张钢板）。
用法：python -X utf8 骑乘动效判据.py [目录，默认 F:\\Daodao]
"""
import os, sys, glob
import numpy as np
from PIL import Image


def stat(p):
    a = np.asarray(Image.open(p).convert("RGBA"))
    m = a[:, :, 3] >= 200
    if m.sum() == 0:
        return None
    ys, xs = np.where(m)
    return a, (int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max()))


def main():
    d = sys.argv[1] if len(sys.argv) > 1 else r"F:\Daodao"
    files = sorted(glob.glob(os.path.join(d, "selfcheck_ride_*.png")))
    if len(files) < 2:
        print("RIDE|checks=1|pass=0|fail=1|FAIL 找不到 selfcheck_ride_*.png")
        return 1
    res, imgs = [], []
    for p in files:
        s = stat(p)
        if s is None:
            continue
        imgs.append(s[0])
        res.append(s[1])
        print("  %s bbox 上=%d 下=%d 左=%d 右=%d" % (os.path.basename(p), *s[1]))
    checks, fails = 0, []
    tops = [r[0] for r in res]
    bots = [r[1] for r in res]
    checks += 1
    dt = max(tops) - min(tops)
    db = max(bots) - min(bots)
    print("  顶部动 %dpx，底部动 %dpx（≥2 算有动）" % (dt, db))
    if dt < 2 and db < 2:
        fails.append("上下都没动（%d/%dpx）" % (dt, db))
    checks += 1
    worst = 0.0
    for i in range(len(imgs)):
        for j in range(i + 1, len(imgs)):
            a, b = imgs[i], imgs[j]
            if a.shape != b.shape:
                continue
            diff = (np.abs(a.astype(np.int16) - b.astype(np.int16)).sum(2) > 24)
            union = (a[:, :, 3] > 40) | (b[:, :, 3] > 40)
            r = diff[union].mean() if union.any() else 0.0
            worst = max(worst, r)
    print("  两两像素差最大 %.2f%%（≥1.5%% 算画面在变）" % (worst * 100))
    if worst < 0.015:
        fails.append("帧间像素差仅 %.2f%%" % (worst * 100))
    print("RIDE|checks=%d|pass=%d|fail=%d|%s" % (checks, checks - len(fails), len(fails),
                                                 "PASS" if not fails else "FAIL"))
    for f in fails:
        print("  FAIL: " + f)
    return 0 if not fails else 2


if __name__ == "__main__":
    sys.exit(main())
