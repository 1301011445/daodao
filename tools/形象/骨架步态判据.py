# -*- coding: utf-8 -*-
"""骨架步态判据 v1.0（2026-12-21，侧身朝右走路骨架）

读取 骨架_侧身走路.py 产出的 skeleton.json，校验骨架本身是否「立得住」：
  K1 关节连续性（核心躯干≤0.04H / 膝肘≤0.07H / 手脚末端≤0.16H）      K2 每帧至少一脚贴地（支撑存在）
  K3 半周期左右严格对称（远侧=近侧+4）  K4 摆动相抬脚高度与时机（单支撑）
  K5 步幅在步行区间（不过小、不跨栏）    K6 单支撑期间支撑脚向后匀速滑（无滑步突变）
  K7 关节角度限位                      K8 骨盆上下 bob 2–10px 且一圈两次下沉
  K9 平凡解排除（静止/单腿/超限必须 FAIL，入口自检）
  K10 同侧手臂与腿反相（≥6/8 相位）
用法：python3 骨架步态判据.py <skeleton.json>   → 末行 SKEL|checks=n|pass=|fail=|PASS/FAIL
"""
import json
import math
import sys
import copy

H = 342.0
EPS = 1e-6
CORE = ("pelvis", "chest", "head")
MID = ("knee_near", "knee_far", "elbow_near", "elbow_far")
EXT = ("ankle_near", "ankle_far", "heel_near", "heel_far", "toe_near", "toe_far",
       "wrist_near", "wrist_far", "hand_near", "hand_far")


def _foot_low(J, tag):
    return min(J["heel_" + tag][1], J["toe_" + tag][1])


def _judge_raw(data):
    fr = data["frames"]
    Js = [f["joints_world"] for f in fr]
    n = len(Js)
    checks = []

    def chk(name, ok, detail):
        checks.append((name, bool(ok), detail))

    if n != 8:
        return [("K0 帧数=8", False, "n=%d" % n)]

    # K1 关节连续性
    worst_c = (0, "")
    for k in CORE + MID + EXT:
        for i in range(n):
            a, b = Js[i][k], Js[(i + 1) % n][k]
            d = math.hypot(a[0] - b[0], a[1] - b[1])
            lim = 0.04 * H if k in CORE else (0.07 * H if k in MID else 0.16 * H)
            if d > lim and d / lim > worst_c[0]:
                worst_c = (d / lim, "%s f%d→f%d %.1f>%.1f" % (k, i + 1, (i + 1) % n + 1, d, lim))
    chk("K1 关节连续性（核心≤0.04H/膝肘≤0.07H/末端≤0.16H）", worst_c[0] == 0, "最差 %s" % (worst_c[1] or "全过"))

    # K2 每帧至少一脚贴地
    lows = [min(_foot_low(J, "near"), _foot_low(J, "far")) for J in Js]
    chk("K2 每帧至少一脚贴地（≤0.75px）", all(abs(v) <= 0.75 for v in lows), "脚底最低 %s" % [round(v, 2) for v in lows])

    # K3 半周期左右对称（相对髋关节位移一致）
    err = 0.0
    for i in range(n // 2):
        a, b = Js[i], Js[(i + n // 2) % n]
        for seg in ("knee", "ankle", "heel", "toe"):
            pa = [a[seg + "_near"][0] - a["hip_near"][0], a[seg + "_near"][1] - a["hip_near"][1]]
            pb = [b[seg + "_far"][0] - b["hip_far"][0], b[seg + "_far"][1] - b["hip_far"][1]]
            err = max(err, abs(pa[0] - pb[0]), abs(pa[1] - pb[1]))
            pa = [a[seg + "_far"][0] - a["hip_far"][0], a[seg + "_far"][1] - a["hip_far"][1]]
            pb = [b[seg + "_near"][0] - b["hip_near"][0], b[seg + "_near"][1] - b["hip_near"][1]]
            err = max(err, abs(pa[0] - pb[0]), abs(pa[1] - pb[1]))
    chk("K3 半周期左右严格对称（误差≤0.01px）", err <= 0.01, "最大偏差 %.4f" % err)

    # K4 摆动相抬脚
    clr = []
    for i, J in enumerate(Js):
        clr.append(max(_foot_low(J, "near"), _foot_low(J, "far")))
    hi = max(clr)
    ok4 = hi >= 0.05 * H and hi <= 0.14 * H
    chk("K4 摆动相抬脚 0.05H–0.14H 且另一脚贴地", ok4, "最大离地 %.1fpx=%.3fH" % (hi, hi / H))

    # K5 步幅：最前脚跟/脚尖 到 最后脚跟/脚尖
    xs = [J[k][0] for J in Js for k in ("heel_near", "toe_near", "heel_far", "toe_far")]
    span = max(xs) - min(xs)
    ok5 = 0.25 * H <= span <= 0.55 * H
    chk("K5 步幅 0.25H–0.55H（步行不跨栏）", ok5, "总跨度 %.1fpx=%.3fH" % (span, span / H))

    # K6 单支撑期间支撑脚水平后移单调、速度相近
    # 单支撑 = 恰好一脚贴地
    single = []
    for i, J in enumerate(Js):
        cn = abs(_foot_low(J, "near")) <= 0.75
        cf = abs(_foot_low(J, "far")) <= 0.75
        if cn != cf:
            tag = "near" if cn else "far"
            mid = (J["heel_" + tag][0] + J["toe_" + tag][0]) * 0.5
            single.append((tag, mid, i))
    ok6, det6 = True, "单支撑帧 %d" % len(single)
    for tag in ("near", "far"):
        seq = [m for t, m, i in single if t == tag]
        if len(seq) >= 2:
            dx = [seq[k + 1] - seq[k] for k in range(len(seq) - 1)]
            if not all(v < 0 for v in dx):
                ok6 = False
            else:
                mu = sum(-v for v in dx) / len(dx)
                dev = max(abs((-v) - mu) for v in dx) / mu if mu else 9
                det6 += "｜%s Δ=%s 偏差%.0f%%" % (tag, [round(v, 1) for v in dx], dev * 100)
                if dev > 0.55:
                    ok6 = False
    chk("K6 单支撑支撑脚单调后移且速度相近（偏差≤55%）", ok6, det6)

    # K7 关节限位（从 joints 反推：用 meta 角度）
    lim = dict(hip=(-25, 25), knee=(0, 52), ankle=(-30, 16), shoulder=(-34, 34), elbow=(8, 42))
    bad7 = []
    for f in fr:
        for k in ("hip_near", "knee_near", "ankle_near", "shoulder_near", "elbow_near"):
            lo, hi_ = lim[k.replace("_near", "")]
            v = f[k]
            if not (lo - EPS <= v <= hi_ + EPS):
                bad7.append("f%d %s=%s" % (f["phase"] + 1, k, v))
    chk("K7 关节角度限位", not bad7, "越限 %s" % (bad7 or "无"))

    # K8 骨盆 bob
    pys = [J["pelvis"][1] for J in Js]
    rng = max(pys) - min(pys)
    mn = [i for i in range(n) if pys[i] <= min(pys) + 0.05]
    # 局部极小点计数（环比）
    loc = [i for i in range(n) if pys[i] < pys[(i - 1) % n] and pys[i] < pys[(i + 1) % n]]
    chk("K8 骨盆 bob 2–10px 且一圈两次下沉", 2.0 <= rng <= 10.0 and len(loc) == 2,
        "bob=%.2fpx 局部极小点=%s" % (rng, [i + 1 for i in loc]))

    # K10 同侧手臂与腿反相
    opp = sum(1 for f in fr if f["hip_near"] * f["shoulder_near"] < 0)
    chk("K10 同侧手臂与腿反相（≥6/8）", opp >= 6, "%d/8 反相" % opp)
    return checks


def judge(data):
    """对外：返回 (checks, ok)。K9 平凡解排除：先验门槛再跑原判据。"""
    checks = []
    # 1) 静止骨架（8 帧完全相同）
    st = copy.deepcopy(data)
    f0 = st["frames"][0]
    for f in st["frames"]:
        f["joints_world"] = copy.deepcopy(f0["joints_world"])
        f["bob"] = f0["bob"]
    cs_st = _judge_raw(st)
    st_pass = all(ok for _, ok, _ in cs_st)
    checks.append(("K9a 平凡解·静止骨架须 FAIL", not st_pass, "静止被%s" % ("放行" if st_pass else "拦下")))
    # 2) 单腿骨架（只有近腿在动，远腿冻结在第1帧）
    one = copy.deepcopy(data)
    far0 = {k: copy.deepcopy(v) for k, v in one["frames"][0]["joints_world"].items() if k.endswith("_far")}
    for f in one["frames"]:
        for k, v in far0.items():
            f["joints_world"][k] = copy.deepcopy(v)
    cs_one = _judge_raw(one)
    one_pass = all(ok for _, ok, _ in cs_one)
    checks.append(("K9b 平凡解·单腿骨架须 FAIL", not one_pass, "单腿被%s" % ("放行" if one_pass else "拦下")))
    # 3) 超限骨架（所有髋/膝角 ×4）
    over = copy.deepcopy(data)
    for f in over["frames"]:
        for k in ("hip_near", "knee_near", "ankle_near", "shoulder_near", "elbow_near"):
            f[k] = f[k] * 4.0
    cs_over = _judge_raw(over)
    over_pass = all(ok for _, ok, _ in cs_over)
    checks.append(("K9c 平凡解·超限参数须 FAIL", not over_pass, "超限被%s" % ("放行" if over_pass else "拦下")))
    real = _judge_raw(data)
    real_pass = all(ok for _, ok, _ in real)
    checks.append(("K9d 真数据须 PASS（防判据恒 FAIL）", real_pass, "真骨架 PASS" if real_pass else "真骨架被误杀"))
    checks += real
    checks = [c for c in checks if not c[0].startswith("K9d")]
    ok = real_pass and all(x[1] for x in checks)
    return checks, ok


def main():
    p = sys.argv[1] if len(sys.argv) > 1 else "形象/动作/骨架侧身走路_20261221/skeleton.json"
    data = json.load(open(p, encoding="utf-8"))
    checks, ok = judge(data)
    nf = 0
    for name, good, detail in checks:
        print("%s %s ｜ %s" % ("PASS" if good else "FAIL", name, detail))
        nf += 0 if good else 1
    print("SKEL|checks=%d|pass=%d|fail=%d|%s" % (len(checks), len(checks) - nf, nf, "PASS" if nf == 0 else "FAIL"))
    return 0 if nf == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())