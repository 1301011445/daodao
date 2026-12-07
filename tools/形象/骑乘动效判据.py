# -*- coding: utf-8 -*-
"""骑乘动效判据 v1.1（Q-240）
看 --dump 出的 selfcheck_ride_* 各帧：停下来骑的时候，人马是不是"蹄子钉地、上身还在活"。
v1.0 只判"上下有一头动了"，结果整只上下浮 11px（蹄子离地）也算 PASS —— 那条口径是错的，已改。

判据（三条全过才算 PASS）：
  ① 上身要有动：内容框顶部起伏 ≥3px（呼吸/点头/剪切带出来的）
  ② 蹄线要钉地：内容框底部起伏 ≤2px（不许整只上下浮，蹄子离地就是"飘"）
  ③ 不是换人：各帧轮廓面积差 ≤6%（形状被整体换掉时面积会跳，单纯呼吸点头不会）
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
    dt = max(tops) - min(tops)
    db = max(bots) - min(bots)
    print("  上身起伏 %dpx（要 ≥3），蹄线起伏 %dpx（要 ≤2）" % (dt, db))

    checks += 1
    if dt < 3:
        fails.append("上身几乎不动（%dpx），停骑还是块板" % dt)

    checks += 1
    if db > 2:
        fails.append("蹄线上下浮 %dpx，坐骑离地了" % db)

    checks += 1
    areas = []
    worst = 0.0
    for i in range(len(imgs)):
        a = imgs[i]
        areas.append(float((a[:, :, 3] > 40).sum()))
        for j in range(i + 1, len(imgs)):
            b = imgs[j]
            if a.shape != b.shape:
                continue
            diff = (np.abs(a.astype(np.int16) - b.astype(np.int16)).sum(2) > 24)
            union = (a[:, :, 3] > 40) | (b[:, :, 3] > 40)
            r = diff[union].mean() if union.any() else 0.0
            worst = max(worst, r)
    print("  帧间像素差最大 %.1f%%（仅供参考，形体一动这个数就大，不当判据）" % (worst * 100))
    if max(areas) / max(1.0, min(areas)) > 1.06:
        fails.append("轮廓面积 {}~{}，差 %.0f%%，疑似换了张图".format(int(min(areas)), int(max(areas)),
                                                                 (max(areas) / min(areas) - 1) * 100))

    print("RIDE|checks=%d|pass=%d|fail=%d|%s" % (checks, checks - len(fails), len(fails),
                                                 "PASS" if not fails else "FAIL"))
    for f in fails:
        print("  FAIL: " + f)
    return 0 if not fails else 2


if __name__ == "__main__":
    sys.exit(main())
