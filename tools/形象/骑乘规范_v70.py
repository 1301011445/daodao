# -*- coding: utf-8 -*-
"""骑乘图规范（ridef_<sp>.png 整图：人+坐骑融合）

为什么要有这一步：
  程序按「图片高度」换算桌面显示大小，所以 ridef 画布高不统一 → 不同形象骑乘时
  显示大小差别巨大（实测 657~998 像素高，差 1.5 倍）。同一匹马，13 号骑着像小马，
  3 号骑着像巨马。这里把 14 张统一到同一画布、同一内容占比、脚底贴底、水平居中，
  只做几何规范化，不动画面内容（不改人设、不改姿势、不重绘）。

判据（脚本可判）：
  R1 画布宽高比 0.85~1.05
  R2 画布高 = 821
  R3 内容高 / 画布高 ≥ 0.94
  R4 左/右/上留白 ≥ 1px
  R5 内容底边距 ≤ 2px（脚底贴底，桌面才不悬空）

用法：
  python 骑乘规范_v70.py            # 规范化并写回（先备份 .bak_ridefit_<时间>）
  python 骑乘规范_v70.py --check    # 只量不写
"""
import os
import sys
import glob
import time
import shutil

from PIL import Image

B = r"F:\Daodao\src\桌面分身\_bundle"
CW, CH = 810, 821          # 统一画布
FILL = 0.965               # 内容高占画布高
NAMES = [l.strip() for l in open(os.path.join(B, "names.txt"), encoding="utf-8") if l.strip()]


def alpha_bbox(im):
    a = im.split()[-1]
    return a.getbbox()


def measure(p):
    im = Image.open(p).convert("RGBA")
    w, h = im.size
    bb = alpha_bbox(im)
    if not bb:
        return dict(path=p, ok=False, why="全透明")
    l, t, r, b = bb
    return dict(path=p, w=w, h=h, ratio=round(w / h, 3),
                l=l, t=t, r=w - r, b=h - b,
                ch=round((b - t) / h, 3), cw=round((r - l) / w, 3))


def check_one(m):
    bad = []
    if not (0.85 <= m.get("ratio", 0) <= 1.05):
        bad.append("R1 宽高比 %.3f" % m.get("ratio", 0))
    if m.get("h") != CH:
        bad.append("R2 画布高 %s" % m.get("h"))
    if m.get("ch", 0) < 0.94:
        bad.append("R3 内容占比 %.3f" % m.get("ch", 0))
    if min(m.get("l", 0), m.get("r", 0), m.get("t", 0)) < 1:
        bad.append("R4 留白 L%d T%d R%d" % (m.get("l", 0), m.get("t", 0), m.get("r", 0)))
    if m.get("b", 99) > 2:
        bad.append("R5 底距 %d" % m.get("b", 99))
    return bad


def norm(p, write=True, stamp=None):
    im = Image.open(p).convert("RGBA")
    bb = alpha_bbox(im)
    if not bb:
        return None
    l, t, r, b = bb
    body = im.crop(bb)
    target_h = int(round(CH * FILL))
    s = target_h / body.height
    nw = max(1, int(round(body.width * s)))
    if nw > CW - 2:                      # 太宽就按宽度收，保持比例
        s = (CW - 2) / body.width
        nw = CW - 2
        target_h = max(1, int(round(body.height * s)))
    body = body.resize((nw, target_h), Image.LANCZOS)
    canvas = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    canvas.alpha_composite(body, ((CW - nw) // 2, CH - target_h))
    if write:
        if stamp:
            shutil.copy2(p, p + ".bak_ridefit_" + stamp)
        canvas.save(p)
    return canvas


def main():
    do_write = "--check" not in sys.argv
    stamp = time.strftime("%Y%m%d_%H%M")
    paths = sorted(glob.glob(os.path.join(B, "ridef_*.png")))
    paths = [p for p in paths if ".bak_" not in p]
    if do_write:
        for p in paths:
            norm(p, True, stamp)
        print("规范化 %d 张（备份后缀 .bak_ridefit_%s）" % (len(paths), stamp))

    checks = passed = 0
    fails = []
    for p in paths:
        sp = int(os.path.basename(p).split("_")[1].split(".")[0])
        m = measure(p)
        bad = check_one(m)
        checks += len(bad) if bad else 1
        if bad:
            fails.append((sp, bad, m))
            print("FAIL %2d %-6s %s | %dx%d ch=%.3f" % (sp, NAMES[sp] if sp < len(NAMES) else "?", "; ".join(bad), m["w"], m["h"], m["ch"]))
        else:
            passed += 1
            print("ok   %2d %-6s %dx%d 内容高占比 %.3f 底距 %d" % (sp, NAMES[sp] if sp < len(NAMES) else "?", m["w"], m["h"], m["ch"], m["b"]))
    total = checks if checks else 1
    print("RIDEFIT|files=%d|pass=%d|fail=%d|%s" % (len(paths), passed, len(fails), "PASS" if not fails else "FAIL"))


if __name__ == "__main__":
    main()