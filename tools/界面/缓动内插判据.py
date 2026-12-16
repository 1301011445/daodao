# -*- coding: utf-8 -*-
# 程序版本：v0.1 | 2026-12-02 | 第4类二轮·Flutter 内插与 stagger 判据：曲线端点/收尾/半程 + 手臂相位错开 + 摆幅随速度 + 弹簧收束
r"""检查 pet.cs 里的缓动与内插是否按 Flutter 的口径落地。

依据（三源）：
  1. Flutter 官方 API：Curves.easeOutCubic / easeInOutSine 的变换定义
     https://api.flutter.dev/flutter/animation/Curves-class.html
  2. Flutter 框架源码 curves.dart（Cubic 控制点 (0.215,0.61,0.355,1.0)）
     https://github.com/flutter/flutter/blob/master/packages/flutter/lib/src/animation/curves.dart
  3. Flutter 官方 Animations 教程里的 staggered（Interval/错相位）用法
     https://docs.flutter.dev/ui/animations

判据（6 条，全部可由本脚本算出）：
  F1 easeOutCubic 端点精确（e(0)=0、e(1)=1，误差 ≤1e-6）
  F2 easeOutCubic 半程 ≥0.60（前半段完成一大半，起步果断不发黏）
  F3 easeOutCubic 末段收尾：最后 10% 的位移占比 ≤3%（收得干净，不拖泥）
  F4 手臂与腿的相位不是死反相：pet.cs 里走路 armPh 的错相位 ∈[0.30,0.45] rad
  F5 手臂摆幅随速度走：走路 armAmp 里有速度项，且在 3.6–5.0 之间
  F6 走路弹簧收束时间 4/(ζω) 落在 0.25–0.50 s，且单次相位推进 ≤1.1 格（掉帧不补帧）
"""
import io, re, sys, os
import math

PET = r"F:\Daodao\src\桌面分身\pet.cs"


def cubic(x):
    # Flutter Curves.easeOutCubic = Cubic(0.215, 0.61, 0.355, 1.0)
    p1x, p1y, p2x, p2y = 0.215, 0.61, 0.355, 1.0
    t = x
    for _ in range(8):
        fx = 3 * (1 - t) ** 2 * t * p1x + 3 * (1 - t) * t ** 2 * p2x + t ** 3 - x
        dfx = 3 * (1 - t) ** 2 * p1x + 6 * (1 - t) * t * (p2x - p1x) + 3 * t * t * (1 - p2x)
        if abs(dfx) < 1e-9:
            break
        t -= fx / dfx
        t = min(1.0, max(0.0, t))
    return 3 * (1 - t) ** 2 * t * p1y + 3 * (1 - t) * t ** 2 * p2y + t ** 3


def main():
    res = []
    e0, e1 = cubic(0.0), cubic(1.0)
    res.append(("F1 easeOutCubic 端点精确", abs(e0) <= 1e-6 and abs(e1 - 1) <= 1e-6,
                "e(0)=%.9f e(1)=%.9f" % (e0, e1)))
    half = cubic(0.5)
    res.append(("F2 半程 >=0.60", half >= 0.60, "e(0.5)=%.3f" % half))
    tail = 1.0 - cubic(0.9)
    res.append(("F3 末10%%位移占比 <=3%%", tail <= 0.03, "末10%%=%.2f%%" % (tail * 100)))
    mono = all(cubic(i / 200.0) <= cubic((i + 1) / 200.0) + 1e-9 for i in range(200))
    res.append(("F3b 单调不回退", mono, "200 点逐点比较"))

    src = io.open(PET, encoding="utf-8").read()

    # F4 armPh 错相位
    m = re.search(r"float armPh = running .*?;\n", src, re.S)
    lags = re.findall(r"ph \+ \(float\)Math\.PI \+ ([0-9.]+)f", src)
    lag_val = float(lags[0]) if lags else 0.0
    ok4 = 0.30 <= lag_val <= 0.45
    res.append(("F4 手臂错相位 0.30-0.45rad", ok4, "lag=%.2f rad（0 表示死反相）" % lag_val))

    # F5 armAmp 随速度：看 armAmp 赋值行 + 速度项 armSpd 行
    m5 = re.search(r"if \(!handsBusy\) armAmp = .{0,200}?;\n", src, re.S)
    line5 = m5.group(0) if m5 else ""
    has_speed = bool(re.search(r"float armSpd = .{0,200}?moveSpeedPxPerSec", src, re.S))
    mf = re.search(r"walking \? \(([0-9.]+)f \+ ([0-9.]+)f \* armSpd\)", src)
    if mf:
        lo, hi = float(mf.group(1)), float(mf.group(1)) + float(mf.group(2)) * 1.0
    else:
        lo = hi = 0.0
    ok5 = has_speed and 3.6 <= lo and hi <= 5.0
    res.append(("F5 摆幅随速度 3.6-5.0", ok5, "含速度项=%s 区间=%.1f-%.1f" % (has_speed, lo, hi)))

    # F6 弹簧收束 + 掉帧不补帧
    m6 = re.search(r"SpringStep\(ref walkFpsCur.*?([0-9.]+)f, ([0-9.]+)f\)", src)
    omega = float(m6.group(1)) if m6 else 0.0
    zeta = float(m6.group(2)) if m6 else 0.0
    settle = 4.0 / (zeta * omega) if omega > 0 and zeta > 0 else 99
    cap = re.search(r"if \(step > ([0-9.]+)f\) step =", src)
    stepcap = float(cap.group(1)) if cap else 99
    ok6 = 0.25 <= settle <= 0.50 and stepcap <= 1.1
    res.append(("F6 弹簧收束 0.25-0.5s 且单步<=1.1", ok6,
                "ω=%.1f ζ=%.2f 收束=%.2fs 单步上限=%.1f格" % (omega, zeta, settle, stepcap)))

    # F7 转身轴（2026-12-02 新增）：方向一变就重开一根 0.18s 的曲线轴，不再硬翻 180°
    m7 = re.search(r"turnPh \+= dt / ([0-9.]+)f", src)
    dur = float(m7.group(1)) if m7 else 0.0
    has_turn_ease = bool(re.search(r"float u = EaseOutCubic\(turnPh\)", src))
    ok7 = 0.15 <= dur <= 0.25 and has_turn_ease
    res.append(("F7 转身轴 0.15-0.25s 且走缓动", ok7,
                "dur=%.2fs 缓动=%s" % (dur, has_turn_ease)))

    # F7b 半程翻转 + 压窄幅度不夸张（最窄 0.70-0.76）
    m7b = re.search(r"turnSquash = 1f - ([0-9.]+)f \*", src)
    amp = float(m7b.group(1)) if m7b else 99.0
    min_w = 1.0 - amp
    half_flip = bool(re.search(r"sideDir = \(turnPh < 0\.5f", src))
    ok7b = 0.24 <= amp <= 0.30 and half_flip
    res.append(("F7b 过半翻面 + 最窄 0.70-0.76", ok7b,
                "最窄=%.2f 半程翻=%s" % (min_w, half_flip)))

    # ---- 第4类五轮：Flutter Curves.elasticOut（衰减正弦）做挥手回弹 ----
    # 来源：curves.dart ElasticOutCurve(period=0.4)：s=period/4；e=2^(-10t)·sin((t-s)·2π/period)+1
    def eo(x, period=0.4):
        if x <= 0.0:
            return 0.0
        if x >= 1.0:
            return 1.0
        s = period / 4.0
        return math.pow(2.0, -10.0 * x) * math.sin((x - s) * math.pi * 2.0 / period) + 1.0

    ec = [eo(i / 1000.0) for i in range(1001)]
    emx = max(ec)
    e1 = abs(eo(0.0)) <= 1e-9 and abs(eo(1.0) - 1.0) <= 1e-9
    res.append(("E1 elasticOut 端点 e(0)=0 e(1)=1", e1, "e(0)=%.6f e(1)=%.6f" % (eo(0.0), eo(1.0))))
    # 峰位与峰高（首峰应过冲 20%~35%，出现在 0.15~0.20）
    pks = [i / 1000.0 for i in range(1, 1000) if ec[i] > ec[i - 1] and ec[i] >= ec[i + 1]]
    first_pk = pks[0] if pks else -1
    overs = (ec[int(round(first_pk * 1000))] - 1.0) if first_pk > 0 else 0.0
    e2 = 0.15 <= first_pk <= 0.20 and 0.20 <= overs <= 0.35
    res.append(("E2 首峰过冲 20%-35% 且在 0.15-0.20", e2, "峰位=%.3f 过冲=%.1f%%" % (first_pk, overs * 100)))
    # 逐次峰衰减：相邻峰过冲比应 ≈ 2^(-10*0.4)=0.0625（每半周期 0.2 衰减 1/16）
    ratio = (ec[int(round(pks[1] * 1000))] - 1.0) / overs if len(pks) > 1 and overs > 0 else -1
    e3 = len(pks) >= 2 and 0.04 <= ratio <= 0.10
    res.append(("E3 二次峰衰减比≈2^-4", e3, "峰数=%d 比值=%.4f" % (len(pks), ratio)))
    # pet.cs 侧：EaseElasticOut 存在且公式项齐全、挥手分支走它且峰值不触发 8.0 上限
    has_fn = bool(re.search(r"static float EaseElasticOut\(float x\)", src))
    has_pow = bool(re.search(r"Math\.Pow\(2\.0, -10\.0 \* x\)", src))
    has_s = bool(re.search(r"float s = period / 4f;", src))
    mw = re.search(r"armAmp = ([0-9.]+)f \* EaseElasticOut\(Math\.Min\(1f, \(t - waveStartAt\) / ([0-9.]+)f\)\)", src)
    wbase = float(mw.group(1)) if mw else 0.0
    wsec = float(mw.group(2)) if mw else 0.0
    peak_amp = wbase * emx
    e4 = has_fn and has_pow and has_s and mw is not None and 0.3 <= wsec <= 0.8 and peak_amp <= 8.0 and wbase > 0
    res.append(("E4 pet.cs 挥手走弹性回弹且峰值<=8.0", e4,
                "函数=%s 公式=%s/%s base=%.1f 时长=%.2fs 峰=%.2f" % (has_fn, has_pow, has_s, wbase, wsec, peak_amp)))

    n = len(res)
    p = sum(1 for r in res if r[1])
    for name, ok, ev in res:
        print("  %s %s  %s" % ("PASS" if ok else "FAIL", name, ev))
    print("EASE|n=%d|pass=%d|fail=%d|%s" % (n, p, n - p, "PASS" if p == n else "FAIL"))
    return 0 if p == n else 1


if __name__ == "__main__":
    sys.exit(main())
