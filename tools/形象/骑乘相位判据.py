# 程序版本：v0.1 | 2026-12-15 | 第3类五轮：骑乘四腿相位与落在哪条腿上，代码级判据
# -*- coding: utf-8 -*-
"""骑乘相位判据（第3类五轮）

看的是「坐骑的腿是不是各走各的」，而不是整匹图一起上下。判据全部从 pet.cs 的骑乘段取数，
不靠肉眼：

R1 相位由走过的距离推      存在 rideDist/strideR*π 这类里程推进（不是拿秒数凑）
R2 落蹄有冲击且幅度受限    shockR 系数 ≤2% 身高，且冲击按 dt 指数衰减
R3 落蹄只压扁不位移        bob 上不再乘 shockR（v2.40 已改成 *0.0f）
R4 俯仰与剪切不过 3°       绕蹄线转会造成"穿地"，>3° 判 FAIL
R5 四腿各自相位            至少要有 2 个独立相位量（前/后腿各一套），只有一个 ridePhase 就 FAIL

用法：python F:\\Daodao\\tools\\形象\\骑乘相位判据.py
末行：RIDEPH|checks=5|pass=n|fail=n|PASS/FAIL
"""
import io, os, re, sys

SRC = r"F:\Daodao\src\桌面分身\pet.cs"


def seg(txt, key, n=1200):
    i = txt.find(key)
    return "" if i < 0 else txt[max(0, i - 200): i + n]


def main():
    if not os.path.exists(SRC):
        print("RIDEPH|checks=5|pass=0|fail=5|FAIL 缺 pet.cs")
        return 1
    txt = io.open(SRC, encoding="utf-8", errors="ignore").read()
    ride = seg(txt, "ridePhase = rideDist / strideR", 900)
    land = seg(txt, "float shockR", 700)

    checks = []

    # R1 里程推进
    ok1 = ("rideDist / strideR" in ride and "Math.PI" in ride)
    checks.append(("R1 相位由里程推", ok1, "ridePhase=rideDist/strideR*π" if ok1 else "没找到里程推进表达式"))

    # R2 落蹄冲击系数与衰减
    m = re.search(r"shockR\s*=\s*tHf\s*\*\s*([0-9.]+)f", land)
    coef = float(m.group(1)) if m else -1
    decay = re.search(r"rideImpulse\s*\*=\s*\(float\)Math\.Exp\(-([0-9.]+)f", txt)
    ok2 = (0 < coef <= 0.02) and (decay is not None)
    checks.append(("R2 落蹄冲击受限", ok2,
                   "shockR 系数 %.3f 身高（≤0.020）%s" % (coef, "，按 dt 指数衰减" if decay else "，缺衰减")))

    # R3 位移不随落蹄
    bob = re.search(r"bobF\s*-=\s*shockR\s*\*\s*([0-9.]+)f", txt)
    k = float(bob.group(1)) if bob else -1
    ok3 = (k == 0)
    checks.append(("R3 落蹄只压扁", ok3, "bobF -= shockR*%.1ff（须为 0.0）" % k if bob else "没找到 bobF 与 shockR 的关系"))

    # R4 俯仰/剪切
    pitch = re.search(r"pitchF\s*=.*?\*\s*([0-9.]+)f", txt)
    shear = re.search(r"shearDeg\s*=.*?\*\s*([0-9.]+)f", txt)
    pv = float(pitch.group(1)) if pitch else -1
    sv = float(shear.group(1)) if shear else -1
    ok4 = 0 < pv <= 3.0 and 0 < sv <= 3.0
    checks.append(("R4 俯仰剪切≤3°", ok4, "pitch=%.1f° shear=%.1f°" % (pv, sv)))

    # R5 四腿独立相位
    legs = re.findall(r"legPhase[0-9A-Za-z_]*|frontPhase[0-9A-Za-z_]*|rearPhase[0-9A-Za-z_]*", txt)
    ok5 = len(set(legs)) >= 2
    checks.append(("R5 四腿各自相位", ok5,
                   "独立相位量 %d 个：%s（只有 ridePhase 一个就是整图同步起伏，没有分腿步态）"
                   % (len(set(legs)), ",".join(sorted(set(legs))) if legs else "无")))

    npass = sum(1 for _, p, _ in checks if p)
    for name, p, detail in checks:
        print("  %s %-14s %s" % ("PASS" if p else "FAIL", name, detail))
    badge = "PASS" if npass == len(checks) else "FAIL"
    print("RIDEPH|checks=%d|pass=%d|fail=%d|%s" % (len(checks), npass, len(checks) - npass, badge))
    return 0 if badge == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
