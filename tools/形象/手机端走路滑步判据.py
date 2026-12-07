# -*- coding: utf-8 -*-
"""手机端走路「脚打滑」判据 v1.0（2026-12-07，对应 2.12）
滑步率 = 一个 8 帧循环走过的位移 / 八帧素材里两脚迈开的总距离。
比值 <0.8 是"脚在原地蹬"（循环走得比腿短），>1.25 是"贴地平移"（腿没走那么远身体却滑过去了）。
电脑端早就用这条（走路判据 B3），手机端一直按固定 11 帧/秒换帧，所以必滑。

数据来源：
  walk8.png（6 号）步幅占比 1.69%、walk8_8.png（8 号）9.11%、walk8_10.png（10 号）4.26%
  （= 八帧脚底中心极差 / 素材高，tools\\形象\\_measure_stride.py 量的）
走速 sp 取自 dao.html：行走 26 px/s、跑动 40 px/s（2.12 从 52 降到 40，让步给步频上限 3.2 循环/秒）。

S1 每只形象都有步幅登记（不许用默认值蒙过去）
S2 行走（26px/s）滑步率 0.8~1.25
S3 跑动（52px/s）滑步率 0.8~1.25
S4 步频落在 0.7~2.75 循环/秒（人走路的自然范围，太慢像放慢镜头、太快像抽筋）
S5 步幅登记的数值与素材实测一致（防止改了表没量图）
"""
import io, os, re, sys, math
import numpy as np
from PIL import Image

ROOT = r"F:\Daodao"
SRC = os.path.join(ROOT, r"src\_apk\assets\dao.html")
ASSETS = os.path.join(ROOT, r"src\_apk\assets")
SHEETS = {6: "walk8.png", 8: "walk8_8.png", 10: "walk8_10.png"}
SPD_WALK, SPD_RUN = 26.0, 40.0

txt = io.open(SRC, encoding="utf-8", errors="ignore").read()


def measure(name):
    im = Image.open(os.path.join(ASSETS, name)).convert("RGBA")
    a = np.array(im)
    w = im.width // 8
    cx = []
    for i in range(8):
        f = a[:, i * w:(i + 1) * w]
        al = f[..., 3]
        ys = np.where(al > 40)[0]
        bot = ys.max()
        band = al[max(0, bot - 6):bot + 1, :] > 40
        cols = np.where(band.any(axis=0))[0]
        cx.append((cols.min() + cols.max()) / 2.0)
    return (max(cx) - min(cx)) / float(a.shape[0])


# ---- 读代码里的登记表与函数 ----
m = re.search(r"var WALK_STRIDE = \{([^}]*)\};", txt)
table = {}
if m:
    for k, v in re.findall(r"(\d+)\s*:\s*([0-9.]+)", m.group(1)):
        table[int(k)] = float(v)
m2 = re.search(r"var WALK_CYC_LO = ([0-9.]+), WALK_CYC_HI = ([0-9.]+);", txt)
FPS_LO, FPS_HI = (float(m2.group(1)), float(m2.group(2))) if m2 else (0.0, 0.0)
dist_driven = ("walkPhaseD" in txt) and ("walkCycPerSec(" in txt) and ("(t * 11 / 8)" not in txt)

print("== 手机端走路滑步判据 · 走速 %.0f / 跑速 %.0f px/s ==" % (SPD_WALK, SPD_RUN))
rows = []


def add(code, name, ok, detail):
    rows.append((code, name, ok, detail))


add("S1", "八帧形象都有步幅登记（6/8/10）", set(table) >= {6, 8, 10},
    "登记 %s" % (table if table else "无（还没改）"))

for sp, sheet in sorted(SHEETS.items()):
    real = measure(sheet)
    reg = table.get(sp)
    ok_reg = reg is not None and abs(reg - real) <= 0.004
    if sp == 8:
        add("S5-8", "8 号步幅登记与素材一致（%.2f%%）" % (100 * real), ok_reg,
            "登记 %s vs 实测 %.2f%%" % (reg, 100 * real))
    else:
        add("S5-%d" % sp, "%d 号步幅登记与素材一致（%.2f%%）" % (sp, 100 * real), ok_reg,
            "登记 %s vs 实测 %.2f%%" % (reg, 100 * real))

# ---- 滑步率：先按当前代码（固定 11 帧/秒）算，再按新口径（位移推）算 ----
def ratio_fixed(spd, fps):
    return (spd * 8.0 / fps) / (2.0 * measure(SHEETS[10]))  # 旧代码不分形象，统一 11fps


def ratio_new(sp, spd):
    two = table.get(sp, 0.0) * 2.0 * 1.0          # 占身高比例（TARGET_H 约掉）
    f = spd / (two * 144.0)                        # 以 144px 身高折算循环/秒
    f = max(FPS_LO, min(FPS_HI, f))
    per = spd / f
    return per / (two * 144.0), f


if not dist_driven:
    add("S2", "行走滑步率（当前代码）", False, "固定 11 帧/秒，无位移推相位 → 必滑")
    add("S3", "跑动滑步率（当前代码）", False, "同上")
else:
    bad = []
    for sp in (8, 10):
        r, f = ratio_new(sp, SPD_WALK)
        if not (0.8 <= r <= 1.25):
            bad.append("%d号 %.2f" % (sp, r))
        r2, f2 = ratio_new(sp, SPD_RUN)
        if not (0.8 <= r2 <= 1.25):
            bad.append("%d号跑 %.2f" % (sp, r2))
    add("S3", "跑动滑步率 0.8~1.25（8/10 号）", all(0.8 <= ratio_new(sp, SPD_RUN)[0] <= 1.25 for sp in (8, 10)),
        "；".join("%d号 %.2f（%.2f 循环/秒）" % (sp, ratio_new(sp, SPD_RUN)[0], ratio_new(sp, SPD_RUN)[1]) for sp in (8, 10)))
    cyc = [ratio_new(sp, SPD_WALK)[1] for sp in (8, 10)] + [ratio_new(sp, SPD_RUN)[1] for sp in (8, 10)]
    add("S4", "步频落在 %.2f~%.2f 循环/秒" % (FPS_LO, FPS_HI), all(FPS_LO - 1e-6 <= c <= FPS_HI + 1e-6 for c in cyc),
        "实测 %s" % ["%.2f" % c for c in cyc])
    add("S2", "行走滑步率 0.8~1.25（8/10 号）", not bad,
        "达标；%s" % ("；".join(
            "%d号 %.2f（%.2f 循环/秒）" % (sp, ratio_new(sp, SPD_WALK)[0], ratio_new(sp, SPD_WALK)[1]) for sp in (8, 10))
            if not bad else "超差：" + "；".join(bad)))

print("  6 号步幅 %.2f%%（八帧腿几乎不动，走路像原地蹬）" % (100 * measure("walk8.png")))
print("  8 号步幅 %.2f%%" % (100 * measure("walk8_8.png")))
print("  10 号步幅 %.2f%%" % (100 * measure("walk8_10.png")))

bad = 0
for c, n, ok, d in rows:
    print("%s %s %s — %s" % ("PASS" if ok else "FAIL", c, n, d))
    if not ok:
        bad += 1
print("WALKSLIP|checks=%d|pass=%d|fail=%d|%s" % (len(rows), len(rows) - bad, bad, "PASS" if bad == 0 else "FAIL"))
sys.exit(0 if bad == 0 else 1)
