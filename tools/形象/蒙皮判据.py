# -*- coding: utf-8 -*-
"""
第3类 二轮 · 蒙皮权重与网格变形判据（v0.1）
依据：Spine 用户手册《权重》《网格》（权重和=100%、Bones 上限、Prune 阈值）
      ACM TOG《Spring Rigs for Skinning》（LBS 大角度塌陷 / candy-wrapper）
      CMU 课程《Skinning》讲义（凸权重 Σw=1、w≥0）
本脚本把 pet.cs 里的骨链 BoneSway 与各加法层原样复算一遍，
不改程序、只判参数与几何，输出 PASS/FAIL。

用法：E:\Python313\python.exe -X utf8 F:\Daodao\tools\形象\蒙皮判据.py
"""
import math, sys

# ---- pet.cs 里的真参数（第 496-499 行 / 9508-9618 行）----
RIG_Y = [0.20, 0.42, 0.62, 0.80, 0.90, 1.00]
RIG_W = [0.34, 0.42, 0.52, 0.62, 0.86, 1.00]
RIG_L = [0.00, 0.55, 1.15, 1.75, 2.30, 2.90]
RIG_SUM = 3.76
STRIPS = 48
TARGET_H = 188.0          # 桌宠身高
AMP_STATIC, AMP_WALK, AMP_RUN = 0.8, 4.6, 7.0
ARM_WALK, ARM_RUN, ARM_WAVE = 3.9 + 0.8 * 1.0, 5.0, 8.0
ADD_RATIO = 0.30          # 加法层 ≤ 底层 30%
STRIP_OVERLAP = 2.4       # 竖重叠 px


def bone_weights(fy):
    """返回该高度上每根骨的有效权重（w2² 斜坡后），已按 Spine Bones=4 剪枝"""
    ws = bone_weights_raw(fy)
    if len(ws) > 4:
        ws = sorted(ws, reverse=True)[:4]
    return ws


def bone_weights_raw(fy):
    ws = []
    for y, w, l in zip(RIG_Y, RIG_W, RIG_L):
        if fy <= y:
            break
        r = (fy - y) / (1.0 - y)
        cw = w * r * r
        if cw > 0.0001:
            ws.append((cw, l))
    return ws


def bone_sway(fy, ph):
    return sum(cw * math.sin(ph - l) for cw, l in bone_weights(fy)) / RIG_SUM


def offset(fy, ph, t, amp, arm_amp, waving, stepping):
    """复算一条带的总横向位移（底层骨链 + 加法层，加法层按代码里同一道上限夹取）"""
    off = amp * bone_sway(fy, ph)
    add = 0.0
    head_cap = min(0.30 * amp, 1.6)
    if head_cap > 0.01 and fy < 0.24:
        add += head_cap * ((0.24 - fy) / 0.24) * math.sin(t * 5.3 + 0.9)
    if stepping and fy > 0.78:
        wt = (fy - 0.78) / 0.22
        add += amp * 0.55 * wt * math.sin(ph - 2.9)
    if waving and fy < 0.68:
        add += 6.0 * (0.68 - fy) * math.sin(t * 7.0)
    cap = max(0.30 * amp, 1.2)
    add = max(-cap, min(cap, add))
    off += add
    # 手臂窗口（0.36~0.66）单开一层，不进加法层上限；两端 0.03 线性淡出（2026-12-04 修）
    if 0.3333333 < fy < 0.6875 and arm_amp > 0.1:
        w2 = math.sin(math.pi * (fy - 0.3333333) / 0.3541667)

        if w2 > 0:
            s1 = math.sin(ph + math.pi + 0.39)
            e1 = abs(s1) ** 0.85
            off += arm_amp * w2 * (e1 if s1 >= 0 else -e1)
    return off


def scan(state):
    (amp, arm_amp, waving, stepping) = state
    worst = 0.0
    worst_at = None
    max_abs = 0.0
    worst_add = 0.0
    for k in range(0, 360, 5):
        ph = math.radians(k)
        t = k / 57.3 * 1.0
        offs = [offset((i + 0.5) / STRIPS, ph, t, amp, arm_amp, waving, stepping)
                for i in range(STRIPS)]
        max_abs = max(max_abs, max(abs(v) for v in offs))
        for i in range(STRIPS - 1):
            d = abs(offs[i + 1] - offs[i])
            if d > worst:
                worst, worst_at = d, (round((i + 0.5) / STRIPS, 3), round((i + 1.5) / STRIPS, 3))
        # 加法层占底层比例
        for i in range(STRIPS):
            fy = (i + 0.5) / STRIPS
            base = abs(amp * bone_sway(fy, ph))
            full = offset(fy, ph, t, amp, arm_amp, waving, stepping)
            add = abs(full - amp * bone_sway(fy, ph))
            if base > 0.5:
                worst_add = max(worst_add, add / base)
    return worst, worst_at, max_abs, worst_add


def main():
    fails = []

    # S1 凸权重：ΣrigW == rigSum，且骨链输出 |sway| ≤ 1.02（不越出凸包）
    sumw = sum(RIG_W)
    poke = 0.0
    for i in range(STRIPS):
        for k in range(0, 360, 10):
            poke = max(poke, abs(bone_sway((i + 0.5) / STRIPS, math.radians(k))))
    ok1 = abs(sumw - RIG_SUM) <= 0.01 and poke <= 1.02
    print(f"{'PASS' if ok1 else 'FAIL'} S1 权重归一化 — ΣrigW={sumw:.2f} rigSum={RIG_SUM} 骨链峰值={poke:.3f}(≤1.02)")
    if not ok1:
        fails.append("S1")

    # S2 单条带影响骨数：剪枝前 ≤6，剪枝后 ≤4（Spine《权重》Bones 默认上限 4）
    eff_max, tot_max = 0, 0
    for i in range(STRIPS):
        fy = (i + 0.5) / STRIPS
        tot_max = max(tot_max, len(bone_weights_raw(fy)))
        eff_max = max(eff_max, len(bone_weights(fy)))
    ok2 = eff_max <= 4 and tot_max <= 6
    print(f"{'PASS' if ok2 else 'FAIL'} S2 影响骨数 — 剪枝前{tot_max} 剪枝后{eff_max}（限 6/4）")
    if not ok2:
        fails.append("S2")

    # S3 连续性：相邻条带位移差 ≤ 1.6px（4 种动作态全相位扫描）
    names = ["静", "走", "跑", "招手"]
    states = [(AMP_STATIC, 1.8, False, False), (AMP_WALK, ARM_WALK, False, True),
              (AMP_RUN, ARM_RUN, False, True), (AMP_WALK, ARM_WAVE, True, False)]
    worst_all = 0.0
    wlines = []
    for nm, st in zip(names, states):
        w, at, ma, ad = scan(st)
        worst_all = max(worst_all, w)
        wlines.append(f"{nm}:Δmax={w:.2f}@fy{at} |off|max={ma:.2f} 加法占比={ad:.0%}")
    ok3 = worst_all <= 1.6
    print(f"{'PASS' if ok3 else 'FAIL'} S3 条带连续 — 相邻位移差最大 {worst_all:.2f}px（限 1.6）｜" + "；".join(wlines))
    if not ok3:
        fails.append("S3")

    # S4 网格密度与覆盖：stripH ≥ 3.5px、重叠 ≥ 0.5*stripH
    strip_h = TARGET_H / STRIPS
    ok4 = strip_h >= 3.5 and STRIP_OVERLAP >= 0.5 * strip_h
    print(f"{'PASS' if ok4 else 'FAIL'} S4 网格密度 — stripH={strip_h:.2f}px 重叠={STRIP_OVERLAP}px（限 ≥3.5 / ≥{0.5*strip_h:.2f}）")
    if not ok4:
        fails.append("S4")

    # S5 相邻骨相位差 ≤1.0rad：两根骨混权时行宽保留 ≥ cos(Δ/2)=0.88，不会塌成一点
    gap = max(abs(RIG_L[i + 1] - RIG_L[i]) for i in range(len(RIG_L) - 1))
    keep90 = math.cos(gap / 2)
    ok5 = gap <= 1.0 and keep90 >= 0.85
    print(f"{'PASS' if ok5 else 'FAIL'} S5 相邻骨相位差 — 最大 {gap:.2f}rad(限 1.0) 对应保宽 {keep90:.3f}(≥0.85)")
    if not ok5:
        fails.append("S5")

    print(f"SKIN|strips={STRIPS}|stripH={strip_h:.2f}|dMax={worst_all:.2f}|effBones={eff_max}|"
          f"{'PASS' if not fails else 'FAIL'}|fail={len(fails)}")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
