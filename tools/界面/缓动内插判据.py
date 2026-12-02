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

    n = len(res)
    p = sum(1 for r in res if r[1])
    for name, ok, ev in res:
        print("  %s %s  %s" % ("PASS" if ok else "FAIL", name, ev))
    print("EASE|n=%d|pass=%d|fail=%d|%s" % (n, p, n - p, "PASS" if p == n else "FAIL"))
    return 0 if p == n else 1


if __name__ == "__main__":
    sys.exit(main())
