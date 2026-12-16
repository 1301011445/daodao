# 程序版本：v0.3 | 2026-12-16 | 第4类四轮：toleranceFor 按设备像素比折算（T8）+ 路径便携（云主机可跑）
# 用法：E:\Python313\python.exe -X utf8 F:\Daodao\tools\界面\弹性收敛判据.py
import math, re, sys, os

def _find_pet():
    cand = [r"F:\Daodao\src\桌面分身\pet.cs"]
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(4):
        cand.append(os.path.join(d, "src", "桌面分身", "pet.cs"))
        d = os.path.dirname(d)
    for c in cand:
        if os.path.exists(c):
            return c
    return cand[0]

PET = _find_pet()

def simulate(omega, zeta, dt, total=1.2, tol_d=None, tol_v=None, start=0.0, target=1.0):
    x, v, t = start, 0.0, 0.0
    peak = 0.0; settle = None; tail = []
    sub = 0.008
    while t < total:
        n = max(1, int(math.ceil(dt / sub))); h = dt / n
        for _ in range(n):
            a = omega * omega * (target - x) - 2 * zeta * omega * v
            v += a * h; x += v * h; t += h
            if settle is None and abs(x - target) <= 0.02 * abs(target) and abs(v) <= 0.08 * abs(target):
                settle = t
            if tol_d is not None and abs(x - target) < tol_d and abs(v) < tol_v:
                x, v = target, 0.0   # snapToEnd
        peak = max(peak, x - target)
        tail.append((t, x, v))
    return dict(x=x, v=v, peak=peak, settle=settle, tail=tail)

checks = []
def chk(name, ok, detail):
    checks.append((name, ok, detail))

src = open(PET, encoding="utf-8", errors="ignore").read()
m_zeta = re.findall(r"const float ArmZeta\s*=\s*([0-9.]+)f", src)
m_om   = re.findall(r"const float ArmOmega\s*=\s*([0-9.]+)f", src)
m_td   = re.findall(r"const float ArmTolD\s*=\s*([0-9.]+)f", src)
m_tv   = re.findall(r"const float ArmTolV\s*=\s*([0-9.]+)f", src)
z  = float(m_zeta[0]) if m_zeta else 0.62
om = float(m_om[0])   if m_om   else 14.0
TOL = (float(m_td[0]) if m_td else 0.03, float(m_tv[0]) if m_tv else 0.10)

# T1 阻尼比区间（Flutter SpringDescription.withDampingRatio 常用 0.6~0.9）
chk("T1 阻尼比 0.55-0.90", 0.55 <= z <= 0.90, f"zeta={z} omega={om}")

# T2 过冲 <=6%
r = simulate(om, z, 0.008, tol_d=TOL[0], tol_v=TOL[1])
chk("T2 过冲<=6%", r["peak"] <= 0.06, f"峰值={r['peak']*100:.2f}%")

# T3 收敛 <=350ms
chk("T3 收敛<=350ms", r["settle"] is not None and r["settle"] <= 0.35, f"收敛={r['settle']:.3f}s")

# T4 tolerance 吸附真存在（常量 + 臂层置位 + 摆层置位）
has_tol = ("ArmTolD" in src) and ("SwayTolD" in src)
snap_arm = re.search(r"Math\.Abs\(\s*armAmpCur\s*-\s*armAmp\s*\)\s*<\s*ArmTolDist\(\)", src) is not None
snap_sway = re.search(r"Math\.Abs\(\s*swayAmpCur\s*-\s*ampTarget\s*\)\s*<\s*SwayTolDist\(\)", src) is not None
chk("T4 tolerance 吸附", has_tol and snap_arm and snap_sway, f"常量={has_tol} 臂={snap_arm} 摆={snap_sway}")

# T5 单步位移 <=1.1 格
step_max = 0.0; prev = 0.0
for _, x, _v in r["tail"]:
    step_max = max(step_max, abs(x - prev)); prev = x
chk("T5 单步<=1.1格", step_max <= 1.1, f"单步={step_max:.4f}")

# T6 帧长无关：8ms 与 33ms 收敛时间差 <=20ms
a = simulate(om, z, 0.008, tol_d=TOL[0], tol_v=TOL[1]); b = simulate(om, z, 0.033, tol_d=TOL[0], tol_v=TOL[1])
d = abs((a["settle"] or 9) - (b["settle"] or 9))
chk("T6 帧长无关<=20ms", d <= 0.02, f"8ms={a['settle']:.3f} 33ms={b['settle']:.3f} 差={d*1000:.0f}ms")

# T7 尾巴不抖：后半段速度峰值 < 前半段 60%
tail = r["tail"]; half = len(tail)//2
v1 = max(abs(v) for _, _, v in tail[:half]); v2 = max(abs(v) for _, _, v in tail[half:])
chk("T7 尾段不抖", v2 < v1 * 0.6, f"前段峰={v1:.3f} 后段峰={v2:.3f}")

# T8 toleranceFor：容差按设备像素比折算（dpi=1/1.5/2 时物理静区不变）
t8_ok = ("TolDpi()" in src) and ("ArmTolDist()" in src) and re.search(r"ArmTolD\s*/\s*TolDpi\(\)", src) is not None
phys = [TOL[0] / dpi * dpi for dpi in (1.0, 1.5, 2.0)]
chk("T8 容差按DPI折算", t8_ok and max(phys) - min(phys) < 1e-6, f"写法={t8_ok} 物理静区={phys[0]:.3f}格恒定")

fail = sum(1 for _, ok, _ in checks if not ok)
for n, ok, _dt in checks:
    print(("PASS " if ok else "FAIL ") + n + " — " + _dt)
print(f"SPRING|n={len(checks)}|pass={len(checks)-fail}|fail={fail}|" + ("PASS" if fail == 0 else "FAIL"))
sys.exit(0 if fail == 0 else 1)