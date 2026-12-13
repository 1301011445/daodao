# 程序版本：v0.1 | 2026-12-02 | 第3类（Live2D Cubism / Spine）判据：分层权重、反相相位、曲线缓动、参数限幅
# -*- coding: utf-8 -*-
"""分层与形变判据（第3类学习落地）

来源：
  1. Live2D Cubism SDK 手册 · Deformer（参数→网格变形、图层独立）
     https://docs.live2d.com/en/cubism-sdk-manual/deformer/
  2. Spine Runtimes 文档 · What is a Spine skeleton（bone 层级 / slot 绘制顺序 / 曲线）
     https://esotericsoftware.com/spine-runtime-architecture
  3. Spine 用户指南 · Curve（贝塞尔/缓入缓出，避免线性匀速）
     https://esotericsoftware.com/spine-curves

口径（落到 pet.cs 的单张立绘变形式上）：
  L1 分层：躯干、手臂、腿必须各自有权重窗口，不能一张图整体平移。
  L2 反相：走路时手臂相位与腿相位差 π（左腿前 = 右手前），同相就是牌子在晃。
  L3 缓动：摆幅曲线不能是纯正弦匀速，端点要有停顿（|sin|^0.85 这类保号缓动）。
  L4 限幅：抬腿/摆幅有显式上限（跑 7.0 / 走 4.6 / 摆 4.7），不许无限放大。
  L5 头颈保护：肩颈线以上不参与摆动（头部权重归零），否则头会甩。
  L6 表情整图：表情靠整图切换，不在脸上叠画符号（怒纹/泪滴）。
"""
import io, os, re, sys

ROOT = r"F:\Daodao" if os.path.isdir(r"F:\Daodao") else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PET = os.path.join(ROOT, "src", "桌面分身", "pet.cs")


def main():
    if not os.path.exists(PET):
        print("FAIL | L1 分层权重 | pet.cs 找不到：%s" % PET)
        print("SKIN|n=1|pass=0|fail=1|PASS=FAIL")
        return 1
    src = io.open(PET, encoding="utf-8", errors="replace").read()
    rows = []

    # L1 分层权重窗口：头段 / 臂段 / 腿段 / 尾段各自有独立门槛（不是一张图整体平移）
    bounds = set(re.findall(r"fy\s*(?:>|>=|<|<=)\s*0\.[\d]+f", src))
    seg = 0
    seg += 1 if re.search(r"fy < 0\.24f", src) else 0
    seg += 1 if re.search(r"fy > 0\.36f && fy < 0\.66f", src) else 0
    seg += 1 if re.search(r"fy > 0\.60f", src) else 0
    seg += 1 if re.search(r"fy > 0\.78f", src) else 0
    rows.append(("L1", "分层权重窗口 ≥3 段", seg >= 3,
                 "命中段 %d（头 / 臂 / 腿 / 尾），门槛写法 %d 种" % (seg, len(bounds))))

    # L2 手臂与腿反相
    anti_pi = "(ph + (float)Math.PI)" in src
    lag = re.findall(r"\+\s*0\.(3[0-9]|4[0-5])f", src)  # 0.30-0.45rad 相位滞后（与 F4 同一口径）
    anti = anti_pi or bool(lag)
    rows.append(("L2", "手臂与腿反相 π 或滞后 0.30-0.45rad", anti,
                 "pi=%s lag命中=%d" % (anti_pi, len(lag))))

    # L3 缓动指数
    m = re.search(r"Math\.Pow\(Math\.Abs\(s1\), ([\d.]+)\)", src)
    eased = bool(m) and float(m.group(1)) < 1.0
    rows.append(("L3", "摆幅曲线有缓动（|sin|^k, k<1）", eased,
                 ("k=%s" % m.group(1)) if m else "未找到缓动写法"))

    # L4 限幅
    run7 = "running ? 7.0f" in src
    walk46 = "(walking ? 4.6f : 0f)" in src
    arm47 = ("(walking ? 4.7f : 1.8f)" in src) or ("armAmp > 4.7f" in src)  # 2026-12-13 口径 v2：接受显式硬限幅
    rows.append(("L4", "抬腿/摆幅限幅 7.0 / 4.6 / 4.7", run7 and walk46 and arm47,
                 "run7=%s walk4.6=%s arm4.7=%s" % (run7, walk46, arm47)))

    # L5 头颈保护
    band = re.search(r"fy > 0\.(\d+)f\s*&&\s*fy < 0\.(\d+)f", src)
    lo = float("0."+band.group(1)) if band else -1.0
    ok5 = lo >= 0.30  # 摆动窗口下沿不低于 0.30，头部条带 fy<0.24 不参与摆动
    rows.append(("L5", "摆动窗口不进头颈（下沿≥0.30）", ok5,
                 "窗口下沿 %.4f（fy<0.24 头部条带不摆）" % lo))

    # L6 表情不叠符号
    bad = len(re.findall(r"DrawString\([^)]*泪|DrawString\([^)]*怒", src))
    rows.append(("L6", "表情不叠插画符号", bad == 0, "命中叠画 %d 处" % bad))

    p = sum(1 for r in rows if r[2] is True)
    f = sum(1 for r in rows if r[2] is False)
    for code, name, ok, detail in rows:
        print(("PASS" if ok else "FAIL") + " | %s %s | %s" % (code, name, detail))
    print("SKIN|n=%d|pass=%d|fail=%d|%s" % (len(rows), p, f, "PASS" if f == 0 else "FAIL"))
    return 0 if f == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
