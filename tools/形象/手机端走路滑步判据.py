# -*- coding: utf-8 -*-
# 程序版本：v1.1 | 2026-12-31 | 动作能力更新：从只查 6/8/10 旧图升级为 14 套当前 walk8_<sp>.png + WALK_STRIDE 全量核对；旧 6 号 walk8.png 不再使用
"""手机端走路「脚打滑」判据 v1.1（2026-12-31，对应 2.60 素材）

滑步率 = 一个 8 帧循环走过的位移 / 八帧素材里两脚迈开的总距离。
比值 <0.8 是"脚在原地蹬"（循环走得比腿短），>1.25 是"贴地平移"（腿没走那么远身体却滑过去了）。
v1.0（2026-12-07）只查 6/8/10 三张旧图（6 号用 walk8.png）；v2.57 起手机端统一按
walk8_<sp>.png 懒加载，14 个形象都有 WALK_STRIDE 登记，本判据随之扩到 14 套。

S1 14 个形象都有步幅登记（0..13）且 14 张 walk8_<sp>.png 齐全、宽可 8 等分
S2 行走（26px/s）滑步率 0.8~1.25（14 个形象）
S3 跑动（40px/s）滑步率 0.8~1.25（14 个形象）
S4 步频落在 WALK_CYC_LO~HI 循环/秒（14 个形象走+跑）
S5 步幅登记的数值与当前条图素材实测一致（容差 0.004；14 套逐一量）
"""
import io, os, re, sys
import numpy as np
from PIL import Image

ROOT = r"F:\Daodao"
SRC = os.path.join(ROOT, r"src\_apk\assets\dao.html")
ASSETS = os.path.join(ROOT, r"src\_apk\assets")
SP_ALL = list(range(14))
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

print("== 手机端走路滑步判据 v1.1 · 走速 %.0f / 跑速 %.0f px/s · 14 套 ==" % (SPD_WALK, SPD_RUN))
rows = []


def add(code, name, ok, detail):
    rows.append((code, name, ok, detail))


def ratio_new(sp, spd):
    two = table.get(sp, 0.0) * 2.0 * 1.0          # 占身高比例（TARGET_H 约掉）
    f = spd / (two * 144.0) if two > 0 else 0.0   # 以 144px 身高折算循环/秒
    fc = max(FPS_LO, min(FPS_HI, f))
    per = spd / fc if fc > 0 else 0.0
    return per / (two * 144.0) if two > 0 else 99.0, fc


missing = [sp for sp in SP_ALL if not os.path.exists(os.path.join(ASSETS, "walk8_%d.png" % sp))]
bad_dim = []
for sp in SP_ALL:
    p = os.path.join(ASSETS, "walk8_%d.png" % sp)
    if os.path.exists(p):
        im = Image.open(p)
        if im.width != 1536 or im.height != 384:
            bad_dim.append("%d:%dx%d" % (sp, im.width, im.height))
add("S1", "14 个形象均有步幅登记且条图齐全", set(table) >= set(SP_ALL) and not missing and not bad_dim,
    "登记=%d/14 缺图=%s 尺寸异=%s" % (len(set(table) & set(SP_ALL)), missing or "无", bad_dim or "无"))

if not dist_driven:
    add("S2", "行走滑步率（当前代码）", False, "无 walkPhaseD/walkCycPerSec 或仍固定 11 帧/秒")
    add("S3", "跑动滑步率（当前代码）", False, "同上")
    add("S4", "步频范围", False, "无 WALK_CYC_LO/HI")
else:
    walk_bad, run_bad, cyc_bad = [], [], []
    for sp in SP_ALL:
        rw, fw = ratio_new(sp, SPD_WALK)
        rr, fr = ratio_new(sp, SPD_RUN)
        if not (0.8 <= rw <= 1.25):
            walk_bad.append("%d号 %.2f" % (sp, rw))
        if not (0.8 <= rr <= 1.25):
            run_bad.append("%d号 %.2f" % (sp, rr))
        for tag, f in (("走", fw), ("跑", fr)):
            if not (FPS_LO - 1e-6 <= f <= FPS_HI + 1e-6):
                cyc_bad.append("%d号%s %.2f" % (sp, tag, f))
    add("S2", "行走滑步率 0.8~1.25（14 个形象）", not walk_bad,
        "超标：" + "；".join(walk_bad) if walk_bad else "14/14 达标")
    add("S3", "跑动滑步率 0.8~1.25（14 个形象）", not run_bad,
        "超标：" + "；".join(run_bad) if run_bad else "14/14 达标")
    add("S4", "步频落在 %.2f~%.2f 循环/秒（14 个形象走+跑）" % (FPS_LO, FPS_HI), not cyc_bad,
        "越界：" + "；".join(cyc_bad) if cyc_bad else "28/28 达标")

# S5 素材实测 vs WALK_STRIDE 登记（当前 walk8_<sp>.png）
matched, mism = [], []
for sp in SP_ALL:
    real = measure("walk8_%d.png" % sp) if sp not in missing else 0.0
    reg = table.get(sp)
    if reg is not None and abs(reg - real) <= 0.004:
        matched.append(sp)
    else:
        mism.append("%d号 登记%s vs 实测%.2f%%" % (sp, reg, 100 * real))
add("S5", "步幅登记与当前 14 套素材实测一致（±0.004）", not mism,
    "一致 %d/14%s" % (len(matched), "" if not mism else "；不一致：" + "；".join(mism)))

bad = 0
for c, n, ok, d in rows:
    print("%s %s %s — %s" % ("PASS" if ok else "FAIL", c, n, d))
    if not ok:
        bad += 1
print("WALKSLIP|checks=%d|pass=%d|fail=%d|%s" % (len(rows), len(rows) - bad, bad, "PASS" if bad == 0 else "FAIL"))
sys.exit(0 if bad == 0 else 1)
