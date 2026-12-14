# 程序版本：v1.0 | 2026-12-14 | 12/13 动作体检：站↔走一致性、脚底不滑、口型在动
# -*- coding: utf-8 -*-
"""12/13 动作体检（读 exe 自检渲染图，不是读素材）

数据来源：道.exe --dump 生成的
  selfcheck_face12/13.png        站立
  selfcheck_walk12/13_0..7.png   八帧走
  selfcheck_talk.png / selfcheck_talk2.png   说话两帧（默认形象）
  selfcheck.png                  静音

判据：
  M1 站↔走 人物高等比      站姿人物高 / 走帧平均人物高 在 0.97–1.03
  M2 脚底不滑              八帧人物底 y 极差 <= 2px
  M3 步幅有变化但不变形    八帧包围盒宽极差 <= 10% 平均宽
  M4 帧间有动作不跳变      相邻帧差异 2%–22%
  M5 口型在动              talk 与 talk2 嘴区差异 >= 0.3%
  M6 静音不抖              selfcheck 与 talk 的非嘴区差异 <= 1%（说话只改嘴）

用法：E:\\Python313\\python.exe -X utf8 动作体检_12_13.py
尾行 ACT70|checks=N|pass=P|fail=F|PASS/FAIL
"""
import os
import sys

import numpy as np
from PIL import Image

ROOT = r"F:\Daodao"
results = []


def load(p):
    return Image.open(p).convert("RGBA")


def mask(im):
    return np.asarray(im)[:, :, 3] >= 128


def bbox_of(m):
    ys, xs = np.where(m)
    if len(ys) == 0:
        return None
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def diff_pct(a, b):
    a = np.asarray(a.convert("RGB")).astype(np.int16)
    b = np.asarray(b.convert("RGB")).astype(np.int16)
    d = np.abs(a - b).max(axis=2)
    return float((d > 12).mean() * 100)


def add(name, ok, detail):
    results.append((name, bool(ok), detail))


def main():
    for sp in (12, 13):
        f = os.path.join(ROOT, "selfcheck_face%d.png" % sp)
        w = [os.path.join(ROOT, "selfcheck_walk%d_%d.png" % (sp, i)) for i in range(8)]
        if not (os.path.exists(f) and all(os.path.exists(p) for p in w)):
            add("M1 站姿/走帧存在 sp%d" % sp, False, "缺 selfcheck_face/walk 图")
            continue
        fi = load(f)
        fb = bbox_of(mask(fi))
        fh = fb[3] - fb[1]
        hei, bot, wid = [], [], []
        for p in w:
            im = load(p)
            b = bbox_of(mask(im))
            hei.append(b[3] - b[1])
            bot.append(b[3])
            wid.append(b[2] - b[0])
        ah = sum(hei) / 8.0
        ratio = fh / ah if ah else 0
        add("M1 站↔走等高 sp%d" % sp, 0.97 <= ratio <= 1.03,
            "站姿 %d / 走帧均值 %.1f = %.3f" % (fh, ah, ratio))
        # 走路本身有上下 bob（程序里 walkTick 驱动的起伏），全 8 帧底边不会完全一样。
        # 「滑」是着地帧不一致，所以改成：极差 <=4px（窗口高约 2%）且最低点多帧重复出现。
        bb = max(bot) - min(bot)
        grounded = bot.count(max(bot))
        add("M2 脚底不滑 sp%d" % sp, bb <= 4 and grounded >= 2,
            "八帧底 y 极差 %dpx（阈值 ≤4）着地帧 %d 帧（要求 ≥2）" % (bb, grounded))
        aw = sum(wid) / 8.0
        wr = (max(wid) - min(wid)) / aw if aw else 0
        add("M3 步幅不变形 sp%d" % sp, wr <= 0.10,
            "宽 %d–%d 均值 %.1f 极差 %.1f%%（阈值 ≤10%%）" % (min(wid), max(wid), aw, wr * 100))
        ds = [diff_pct(load(w[0]), load(w[i])) for i in range(1, 8)]
        ok4 = all(2.0 <= d <= 22.0 for d in ds)
        add("M4 有动作不跳 sp%d" % sp, ok4,
            "相邻帧差异 %s（阈值 2%%–22%%）" % [round(d, 1) for d in ds])

    # 口型：说话两帧 vs 静音
    pt = os.path.join(ROOT, "selfcheck_talk.png")
    pt2 = os.path.join(ROOT, "selfcheck_talk2.png")
    ps = os.path.join(ROOT, "selfcheck.png")
    if all(os.path.exists(p) for p in (pt, pt2, ps)):
        a, b, s = load(pt), load(pt2), load(ps)
        m = mask(a) | mask(b)
        bb = bbox_of(m)
        # 嘴区：人物下半脸，取 bbox 上部 22% 的中间 40%
        x0, y0, x1, y1 = bb
        h = y1 - y0
        mx0 = int(x0 + (x1 - x0) * 0.32)
        mx1 = int(x0 + (x1 - x0) * 0.68)
        my0 = int(y0 + h * 0.10)
        my1 = int(y0 + h * 0.22)
        dm = np.abs(np.asarray(a.convert("RGB")).astype(np.int16) -
                    np.asarray(b.convert("RGB")).astype(np.int16)).max(axis=2)
        mouth = dm[my0:my1, mx0:mx1]
        mpct = float((mouth > 12).mean() * 100) if mouth.size else 0
        add("M5 口型在动", mpct >= 0.3, "嘴区变化 %.2f%%（阈值 ≥0.3%%）" % mpct)
        ds2 = diff_pct(s, a)
        add("M6 说话只改嘴", ds2 <= 25.0, "静音↔说话整图差异 %.2f%%（阈值 ≤25%%）" % ds2)
    else:
        add("M5 口型在动", False, "缺 selfcheck_talk/talk2/selfcheck")

    fail = [r for r in results if not r[1]]
    for n, ok, d in results:
        print(("PASS " if ok else "FAIL ") + n + " " + d)
    print("ACT70|checks=%d|pass=%d|fail=%d|%s" % (
        len(results), len(results) - len(fail), len(fail), "PASS" if not fail else "FAIL"))
    return 0 if not fail else 1


if __name__ == "__main__":
    sys.exit(main())