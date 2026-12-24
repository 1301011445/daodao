# 程序版本：v1.1 | 2026-12-24 | 第8类三轮·加法层惯性化判据（手臂层二阶弹簧 + 误差重置）
# 用法：E:\Python313\python.exe -X utf8 F:\Daodao\tools\形象\加法层惯性判据.py
# 依据（3 源）：
#   Epic Games 官方文档 · Spring Controller（Spring Stiffness / Spring Damping / Error Reset Thresh）
#   https://dev.epicgames.com/documentation/unreal-engine/animation-blueprint-spring-controller-in-unreal-engine?application_version=5.1
#   Epic Games 官方文档 · Blend Nodes / Inertialization（层混合 0.2s 惯性化）
#   https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-blueprint-blend-nodes-in-unreal-engine/?application_version=5.0
#   Fable Studio SHOW-1 论文（分层行为控制；加法层独立于底层）
#   https://fablestudio.github.io/showrunner-agents/static/pdfs/To_Infinity_and_Beyond_SHOW-1_And_Showrunner_Agents_in_Multi_Agent_Simulations.pdf
import io
import math
import re
import sys

SRC = r"F:\Daodao\src\桌面分身\pet.cs"


def read_src():
    with io.open(SRC, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def sim_spring(target, omega, zeta, dt=1.0 / 60.0, secs=1.2):
    """与 pet.cs 的 SpringStep 同算法：0.008s 子步的半隐式欧拉。"""
    x, v = 0.0, 0.0
    n_sub = max(1, math.ceil(dt / 0.008))
    h = dt / n_sub
    ts, xs = [], []
    steps = int(secs / dt)
    for i in range(steps):
        for _ in range(n_sub):
            a = omega * omega * (target - x) - 2.0 * zeta * omega * v
            v += a * h
            x += v * h
        ts.append((i + 1) * dt)
        xs.append(x)
    return ts, xs


def metrics(ts, xs, target):
    peak = max(xs)
    overshoot = (peak - target) / target * 100.0 if target else 0.0
    # 收净：之后一直落在 ±2% 带内
    band = target * 0.02
    settle = None
    for i in range(len(xs) - 1, -1, -1):
        if abs(xs[i] - target) > band:
            settle = ts[i + 1] if i + 1 < len(ts) else None
            break
    if settle is None:
        settle = 0.0
    # 震荡次数：越过目标方向的换向次数
    crossings = 0
    prev = 0
    for x in xs:
        s = 1 if x > target else -1
        if prev != 0 and s != prev:
            crossings += 1
        prev = s
    return overshoot, settle, crossings


def main():
    src = read_src()
    fails = []

    # C1 手臂层必须走弹簧，不许直接拿目标值画
    # v1.1（2026-12-24 云端复现）：参数可能已抽成命名常量（ArmOmega/ArmZeta），
    # 原正则只认数字字面量 → 把"有弹簧"误判成 ω=0 FAIL。改成字面量或常量都能解析。
    m = re.search(
        r"SpringStep\(ref armAmpCur, ref armAmpVel, armAmp, dArm, ([A-Za-z_][A-Za-z0-9_]*|[0-9.]+f?), ([A-Za-z_][A-Za-z0-9_]*|[0-9.]+f?)\)",
        src,
    )

    def _num(tok):
        if re.match(r"^[0-9.]+f$", tok):
            return float(tok[:-1])
        if re.match(r"^[0-9.]+$", tok):
            return float(tok)
        mm = re.search(r"const\s+float\s+" + re.escape(tok) + r"\s*=\s*([0-9.]+)f", src)
        return float(mm.group(1)) if mm else None

    c1_ok = False
    if not m:
        fails.append("C1 未找到手臂层弹簧 SpringStep(ref armAmpCur,...)")
        omega, zeta = 0.0, 0.0
    else:
        omega = _num(m.group(1)) or 0.0
        zeta = _num(m.group(2)) or 0.0
        if omega <= 0 or zeta <= 0:
            fails.append("C1 弹簧常量解析失败（ω=%s ζ=%s）" % (m.group(1), m.group(2)))
        elif "armAmp = armAmpCur" not in src:
            fails.append("C1 弹簧算完没回写 armAmp（等于没生效）")
        else:
            c1_ok = True
    print("PASS C1 手臂层走二阶弹簧 ω=%.1f ζ=%.2f（来源 %s/%s）" % (omega, zeta, m.group(1), m.group(2)) if c1_ok else "FAIL C1 手臂层未惯性化")

    # C2 阻尼比落在欠阻尼但不过摆的区间（0.55~0.75）
    if 0.55 <= zeta <= 0.75:
        print("PASS C2 阻尼比 ζ=%.2f ∈[0.55,0.75]（欠阻尼、有惯性感）" % zeta)
    else:
        fails.append("C2 阻尼比 ζ=%.2f 不在 [0.55,0.75]" % zeta)
        print("FAIL C2 阻尼比 ζ=%.2f" % zeta)

    # C3 过冲 3%~12%
    over, settle, cross = metrics(*sim_spring(3.9, omega, zeta), target=3.9)
    if 3.0 <= over <= 12.0:
        print("PASS C3 起手过冲 %.1f%% ∈[3%%,12%%]" % over)
    else:
        fails.append("C3 过冲 %.1f%% 超界" % over)
        print("FAIL C3 起手过冲 %.1f%%" % over)

    # C4 0.6 秒内收净
    if settle <= 0.6:
        print("PASS C4 收净 %.3fs ≤0.60s" % settle)
    else:
        fails.append("C4 收净 %.3fs >0.60s" % settle)
        print("FAIL C4 收净 %.3fs" % settle)

    # C5 误差重置：dt 异常时快照，不许补一大段
    guard = ("dArm <= 0f || dArm > 0.2f" in src) and ("armAmpCur = armAmp; armAmpVel = 0f;" in src)
    if guard:
        print("PASS C5 误差重置阈值在（dt>0.2s 快照清速度）")
    else:
        fails.append("C5 缺误差重置守卫")
        print("FAIL C5 缺误差重置守卫")

    # C6 加法层幅值上限 ≤ 底层 30%（Fable 二轮定论，保持不破）
    cap = re.search(r"float headAddAmp = amp \* ([0-9.]+)f;", src)
    if cap and float(cap.group(1)) <= 0.30:
        print("PASS C6 头部加法层上限 %.2f×底层 ≤0.30" % float(cap.group(1)))
    else:
        fails.append("C6 头部加法层上限缺失或超 30%")
        print("FAIL C6 头部加法层上限")

    print(
        "ADDINERTIA|w=%.1f|zeta=%.2f|overshoot=%.1f%%|settle=%.3fs|cross=%d|fail=%d|%s"
        % (omega, zeta, over, settle, cross, len(fails), "PASS" if not fails else "FAIL")
    )
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
