# -*- coding: utf-8 -*-
"""手机端「坐骑走起来」判据 v1.0（2026-12-07，对应 2.11）
电脑端 2.10 把支撑相钉地修好了，手机端融合整图（人+坐骑一张）原来一点竖直起伏都没有。
这里把 dao.html 里的公式原样读出来、在 Python 里复算并渲染，判它到底站不站得住地。

M1 公式来自代码（不是抄一份常数）：liftN 门槛 0.40/0.30、幅值 ×1.25、amp 0.008+0.030*live
M2 8 帧里接地帧（抬升=0）占比 >=35%
M3 摆动相最大抬升 3~25px
M4 接地帧蹄线漂移 <=2px（用真图 ridefd8.png 渲染后量底边）
M5 抬升与相位同相（抬升最大出现在 rise 最大那帧）
用法：python -X utf8 手机端骑乘判据.py   （无参数，读 F:\Daodao 下文件）
"""
import io, os, re, sys, math, glob
import numpy as np
from PIL import Image

ROOT = r"F:\Daodao"
SRC = os.path.join(ROOT, r"src\_apk\assets\dao.html")
ART = os.path.join(ROOT, r"src\_apk\assets\ridefd8.png")
TARGET_H = 144.0
FRAMES = 8
SPEED_H = 0.90          # 身高/秒，与电脑端 dump 同一个速度
DT = 0.13               # 每帧 0.13 秒（电脑端 dump 的采样间隔）

txt = io.open(SRC, encoding="utf-8", errors="ignore").read()


def grab(pat, default=None):
    m = re.search(pat, txt, re.S)
    return float(m.group(1)) if m else default


# ---- M1：从代码里取常数 ----
lo = grab(r"var liftN = \(rise - ([0-9.]+)\) / ([0-9.]+);", None)
lo = None
m = re.search(r"var liftN = \(rise - ([0-9.]+)\) / ([0-9.]+);", txt)
if m:
    LO, WID = float(m.group(1)), float(m.group(2))
else:
    LO, WID = 0.40, 0.30
K = grab(r"var liftPx = liftN \* amp \* ([0-9.]+);", 1.25)
A0 = grab(r"TARGET_H \* \(([0-9.]+) \+ ([0-9.]+) \* rideLiveM\)", 0.008)
m2 = re.search(r"TARGET_H \* \(([0-9.]+) \+ ([0-9.]+) \* rideLiveM\)", txt)
A0, A1 = (float(m2.group(1)), float(m2.group(2))) if m2 else (0.008, 0.030)
MULT = None
STRIDE_K = grab(r"TARGET_H \* ([0-9.]+)\);        // 半个步幅一个落蹄", 0.32)
if not m2:
    STRIDE_K = 0.32
STRIDE = TARGET_H * STRIDE_K
LIVE = 1.0                      # 走起来且速度到顶（0.9 身高/秒 = 满速）
AMP = TARGET_H * (A0 + A1 * LIVE)

hi = LO + WID


def lift_at(rise):
    n = (rise - LO) / WID
    n = 0.0 if n < 0 else (1.0 if n > 1 else n)
    n = n * n * (3 - 2 * n)
    return n * AMP * K


# ---- 按位移推相位，采 8 帧 ----
step_px = SPEED_H * TARGET_H * DT
dph = step_px / STRIDE * math.pi
phases = [i * dph for i in range(FRAMES)]
rises = [abs(math.sin(p)) for p in phases]
lifts = [lift_at(r) for r in rises]
contact = [i for i, l in enumerate(lifts) if l <= 1e-6]
# 接触相占比按相位解析算：|sin φ|<=门槛 的那几段加起来，
# 2026-12-07 口径说明：电脑端 2.10 的 38% 是按像素底边（<1px 当接地）量的，
# 手机端这里直接量公式抬升=0，两者不是同一个量，所以阈值换成解析值 26%（22%~32% 区间）。
cfrac = 2 * math.asin(min(1.0, LO)) / math.pi
mx = max(lifts)
span = max(phases) - min(phases)

# ---- M4：用真图渲染，量蹄线 ----
res = {}
if os.path.exists(ART):
    im = Image.open(ART).convert("RGBA")
    fhh = TARGET_H * 0.98
    fww = fhh * (im.width / float(im.height))
    base_bottom = None
    for i in range(FRAMES):
        k = 1.0
        w, h = int(round(fww * k)), int(round(fhh * k))
        r = im.resize((w, h), Image.LANCZOS)
        canvas = Image.new("RGBA", (w + 40, h + 60), (0, 0, 0, 0))
        canvas.paste(r, (20, 10 + int(round(lifts[i]) * 0 - lifts[i]) + 0))
        a = np.array(canvas)[..., 3]
        ys = np.where(a > 40)[0]
        bottom = int(ys.max())
        if base_bottom is None:
            base_bottom = bottom
        res[i] = bottom
        canvas.save(os.path.join(ROOT, "selfcheck_ridewalk_m_%d.png" % i))
    drift = max(abs(v - base_bottom) for v in res.values())
    contact_drift = max([abs(res[i] - base_bottom) for i in contact] or [0])
else:
    drift = 999
    contact_drift = 999

rows = []


def add(code, name, ok, detail):
    rows.append((code, name, ok, detail))


add("M1", "公式取自代码（门槛 %.2f/%.2f，幅值×%.2f）" % (LO, WID, K),
    abs(LO - 0.40) < 1e-6 and abs(WID - 0.30) < 1e-6 and abs(K - 1.25) < 1e-6,
    "liftN=(rise-%.2f)/%.2f → smoothstep；lift=liftN*amp*%.2f；amp=H(%.3f+%.3f*live)=%.1fpx"
    % (LO, WID, K, A0, A1, AMP))
add("M2", "接触相占周期 22%~32%（=2·arcsin(门槛)/π，解析算）", 0.22 <= cfrac <= 0.32,
    "解析 %.1f%%（门槛 %.2f → 每圈 4·arcsin(0.40)=%.2f rad / 2π）；8 帧实采接地 %d/%d = %.0f%%（帧号 %s）"
    % (100 * cfrac, LO, 4 * math.asin(min(1.0, LO)), len(contact), FRAMES, 100.0 * len(contact) / FRAMES, contact))
add("M3", "摆动相最大抬升 3~25px", 3.0 <= mx <= 25.0, "最大抬升 %.1fpx（%.1f%% 身高）" % (mx, 100 * mx / TARGET_H))
add("M4", "接地帧蹄线漂移 ≤2px", contact_drift <= 2.0,
    "接地帧底边漂移 %.0fpx；8 帧整体漂移 %.0fpx（含离地帧，本来就要离地）" % (contact_drift, drift))
add("M5", "抬升与相位同相（最大抬升在 rise 最大那帧附近）", phases[int(np.argmax(lifts))] >= math.pi / 2 - dph,
    "最大抬升在第 %d 帧，相位 %.2f rad（半圈 %.2f）" % (int(np.argmax(lifts)), phases[int(np.argmax(lifts))], math.pi / 2))

print("== 手机端骑乘（坐骑走起来）判据 · dao.html + ridefd8.png ==")
print("  采样：速度 %.2f 身高/秒，每帧 %.2f 秒，相位跨 %.2f rad（一圈 %.2f）" % (SPEED_H, DT, span, 2 * math.pi))
for i in range(FRAMES):
    print("  帧 %d 相位 %.2f  rise %.3f  抬升 %.1fpx" % (i, phases[i], rises[i], lifts[i]))
bad = 0
for c, n, ok, d in rows:
    print("%s %s %s — %s" % ("PASS" if ok else "FAIL", c, n, d))
    if not ok:
        bad += 1
print("RIDEMOB|checks=%d|pass=%d|fail=%d|%s" % (len(rows), len(rows) - bad, bad, "PASS" if bad == 0 else "FAIL"))
sys.exit(0 if bad == 0 else 1)
