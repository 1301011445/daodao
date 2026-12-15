# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-07 | 骑乘"走起来"的蹄线接触判据（四足步态接触相）
"""骑乘移动判据 v1.0（第3类四轮）

背景（来源见 乐谱学习_第3类四轮_四足步态接触相.md）：
  - GDC 2016《Animating Quadruped Characters in The 'Flame in The Flood'》：四足角色最核心的问题是
    foot sliding，接触相没对齐，整只就是在滑。
  - arXiv 1404.2053：四足步态用 leg impact phase（着地相）+ contact phase（支撑相）两个相位参数描述，
    支撑相里蹄子必须踩在地面线上。
  - Snake Hill Games / dev.to foot-locking：支撑相内 root 位移与脚部位移必须相互抵消，
    支撑帧的脚在世界坐标里是静止的。

「道」的坐骑是单张融合图（ridef_*），没有可动的四条腿，能做的等价物只有一条：
**落蹄帧整图底必须回到地面基准线，不许陷进地面（穿透）也不许整只悬空；腾空帧要有抬升。**

判据（五条全过才算 PASS）：
  M1 帧数 8 且相位跨度 ≥2π（一个完整步态周期）
  M2 蹄线穿透 ≤2px（以停骑帧的底边为地面基准线，往下陷就是穿透）
  M3 接地帧占比 ≥35%（|底边-基准线| ≤2px 的帧至少 3 帧）
  M4 腾空抬升 3–25px（要有步态起伏，不能贴地滑）
  M5 头顶与蹄线起伏同相：皮尔逊相关 ≥0.5（落地时上身也最低）

用法：python -X utf8 骑乘移动判据.py [目录，默认 F:\\Daodao]
"""
import os
import sys
import glob
import math

import numpy as np
from PIL import Image


def bbox(p):
    a = np.asarray(Image.open(p).convert("RGBA"))
    m = a[:, :, 3] >= 200
    if m.sum() == 0:
        return None
    ys, xs = np.where(m)
    return int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max()), a


def corr(xs, ys):
    x = np.asarray(xs, dtype=float)
    y = np.asarray(ys, dtype=float)
    if x.std() < 1e-6 or y.std() < 1e-6:
        return 0.0
    return float(((x - x.mean()) * (y - y.mean())).mean() / (x.std() * y.std()))


def main():
    d = sys.argv[1] if len(sys.argv) > 1 else r"F:\Daodao"
    idle = sorted(glob.glob(os.path.join(d, "selfcheck_ride_[0-9]*.png")))
    walk = [p for p in sorted(glob.glob(os.path.join(d, "selfcheck_ridewalk_*.png"))) if "_m_" not in os.path.basename(p)]
    if len(walk) < 8 or len(idle) < 2:
        print("RIDEWALK|checks=1|pass=0|fail=1|FAIL 缺图 idle=%d walk=%d" % (len(idle), len(walk)))
        return 1

    ibots = [bbox(p)[1] for p in idle]
    base = float(np.median(ibots))
    print("  地面基准线（停骑帧底边中位数）= %.1f，停骑底边 %s" % (base, ibots))

    tops, bots, h = [], [], 0
    for p in walk:
        r = bbox(p)
        tops.append(r[0])
        bots.append(r[1])
        h = max(h, r[1] - r[0])
        print("  %s 上=%d 下=%d 相对基准=%+d" % (os.path.basename(p), r[0], r[1], r[1] - int(base)))

    spans = []
    plog = os.path.join(d, "_ridewalk_phase.txt")
    if os.path.exists(plog):
        for line in open(plog, encoding="utf-8", errors="ignore"):
            if "phase=" in line:
                spans.append(float(line.split("phase=")[1].split()[0]))
    phase_span = (max(spans) - min(spans)) if spans else 0.0

    pen = max(b - base for b in bots)                 # 往下陷多少（正数=穿透地面）
    lift = base - min(bots)                            # 往上抬多少
    grounded = sum(1 for b in bots if abs(b - base) <= 2)
    gents = grounded / float(len(bots))
    r_tb = corr(tops, bots)

    print("  相位跨度 %.2f rad（要 ≥6.28）；穿透 %+dpx（要 ≤2）；抬升 %dpx（要 3–25）" % (phase_span, pen, lift))
    print("  接地帧 %d/%d = %.0f%%（要 ≥35%%）；头顶-蹄线相关 %.2f（要 ≥0.5）"
          % (grounded, len(bots), gents * 100, r_tb))

    checks, fails = 0, []

    checks += 1
    if len(walk) < 8 or phase_span < 6.28:
        fails.append("帧数/相位不足一个步态周期（%d 帧，%.2f rad）" % (len(walk), phase_span))

    checks += 1
    if pen > 2:
        fails.append("落蹄帧整图陷到地面线以下 %+dpx（穿地，看着像砸进地里）" % pen)

    checks += 1
    if gents < 0.35:
        fails.append("接地帧只占 %.0f%%，蹄子基本没踩在基准线上" % (gents * 100))

    checks += 1
    if lift < 3 or lift > max(6, int(h * 0.25)):
        fails.append("腾空抬升 %dpx，不在 3–%dpx 区间（贴地滑或整只飞）" % (lift, max(6, int(h * 0.25))))

    checks += 1
    if r_tb < 0.5:
        fails.append("头顶与蹄线起伏不同相（相关 %.2f），落地时上身没跟着低" % r_tb)

    print("RIDEWALK|checks=%d|pass=%d|fail=%d|%s" % (checks, checks - len(fails), len(fails),
                                                     "PASS" if not fails else "FAIL"))
    for f in fails:
        print("  FAIL: " + f)
    return 0 if not fails else 2


if __name__ == "__main__":
    sys.exit(main())
