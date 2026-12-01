# -*- coding: utf-8 -*-
"""帧调度判据 v0.1（2026-12-01 学习第1类·WinForms 帧调度三轮）
读运行中「道」的 /diag，判 F1-F6，输出 PASS/FAIL 与真实数字。
用法: python 帧调度判据.py [--url http://127.0.0.1:8848/diag]
来源口径: 微软 WinForms Timer / GC LatencyMode 文档 + /diag 自测数据。
"""
import sys, re, os, json
from urllib.request import urlopen

URL = "http://127.0.0.1:8848/diag"
for a in sys.argv[1:]:
    if a.startswith("--url="):
        URL = a.split("=", 1)[1]

# 判据阈值（写清，能脚本判）
T = {
    "F1_avg_ms":      (14.0, 18.0),   # 平均帧间隔：16ms 目标 ±2
    "F2_p95_ratio":   1.50,           # p95 ≤ 1.5×avg（允许一帧余量：25ms 内属于软动画可接受抖动）
    "F2_p95_abs":     24.0,           # 且 p95 绝对值 ≤24ms（不到 1.5 个 16ms 帧）
    "F3_max_ms":      35.0,           # 单帧最长不超过 2 个量子的余量
    "F4_paint_p95":   2.5,            # 单帧绘制 p95 ≤2.5ms（16ms 预算的 15.6%）
    "F4_paint_max":   6.0,
    "F5_interval":    16,
    "F6_ver_min":     168,            # 本次改动随 v168 起生效
}

def num(s, key):
    m = re.search(key + r"=([0-9.]+)", s)
    return float(m.group(1)) if m else None

def main():
    # 抖动判定必须抗单次事件：连采 3 个 300 帧窗口（每窗约 5s），取 p95 与 max 的中位数，
    # 单个 60 秒提醒检查造成的长帧不会把整轮判成 FAIL，也不会因为刚好没采到就假 PASS。
    wins = []
    for _ in range(3):
        try:
            raw = urlopen(URL, timeout=3).read().decode("utf-8", "ignore")
        except Exception as e:
            print("FAIL|取不到 /diag：%s" % e)
            return 2
        wins.append(raw)
        __import__("time").sleep(5)
    raw = wins[-1]
    def med(vals):
        v = sorted(vals)
        return v[len(v) // 2]
    ivS = [re.search(r"p95=([0-9.]+)\|max=([0-9.]+)", w).groups() for w in wins]
    ivP95 = med([float(a) for a, _ in ivS]); ivMax = med([float(b) for _, b in ivS])
    pm = re.search(r"paint\(n=\d+\|avg=([0-9.]+)\|p50=([0-9.]+)\|p95=([0-9.]+)\|max=([0-9.]+)\)", raw)
    ivA = float(re.search(r"iv\(n=\d+\|avg=([0-9.]+)", raw).group(1))
    if not pm:
        print("FAIL|diag 格式不认识: " + raw[:120])
        return 2
    pmA, pmP50, pmP95, pmMax = map(float, pm.groups())
    interval = num(raw, "interval")
    ver = num(raw, "ver")
    print("采样 3 窗 p95: %s / max: %s（取中位数）" %
          ([float(a) for a, _ in ivS], [float(b) for _, b in ivS]))

    res = []
    def chk(code, ok, detail):
        res.append((code, ok, detail))

    lo, hi = T["F1_avg_ms"]
    chk("F1 平均帧间隔", lo <= ivA <= hi, "avg=%.1fms 目标 %.0f–%.0f" % (ivA, lo, hi))
    ratio = ivP95 / ivA if ivA else 99
    chk("F2 p95抖动比", ratio <= T["F2_p95_ratio"] and ivP95 <= T["F2_p95_abs"],
        "p95/avg=%.2f 上限 %.2f，p95=%.1fms 上限 %.0fms" % (ratio, T["F2_p95_ratio"], ivP95, T["F2_p95_abs"]))
    chk("F3 最长单帧", ivMax <= T["F3_max_ms"], "max=%.1fms 上限 %.0f" % (ivMax, T["F3_max_ms"]))
    chk("F4 绘制耗时", pmP95 <= T["F4_paint_p95"] and pmMax <= T["F4_paint_max"],
        "paint p95=%.1f max=%.1f 上限 %.1f/%.1f" % (pmP95, pmMax, T["F4_paint_p95"], T["F4_paint_max"]))
    chk("F5 计时器间隔", interval == T["F5_interval"], "interval=%s 应为 %d" % (interval, T["F5_interval"]))
    chk("F6 版本生效", ver is not None and ver >= T["F6_ver_min"], "ver=%s 应 ≥ %d" % (ver, T["F6_ver_min"]))
    # F7 代码级：GC 低延迟模式确实写进源码（不只是跑起来好看）
    src = r"F:\Daodao\src\桌面分身\pet.cs"
    code_ok = False
    if os.path.exists(src):
        txt = open(src, encoding="utf-8").read()
        code_ok = ("GCLatencyMode.SustainedLowLatency" in txt)
    chk("F7 源码含GC低延迟", code_ok, "pet.cs " + ("含 SustainedLowLatency" if code_ok else "缺 SustainedLowLatency"))

    npass = sum(1 for _, ok, _ in res if ok)
    for code, ok, d in res:
        print("%s|%s|%s" % (code, "PASS" if ok else "FAIL", d))
    print("FRAME_SCHED|n=%d|pass=%d|fail=%d|%s" % (len(res), npass, len(res) - npass, "PASS" if npass == len(res) else "FAIL"))
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "帧调度判据.json")
    try:
        json.dump({"ts": __import__("time").strftime("%Y-%m-%d %H:%M:%S"), "raw": raw,
                   "checks": [{"code": c, "ok": o, "detail": d} for c, o, d in res]},
                  open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    except Exception:
        pass
    return 0 if npass == len(res) else 1

if __name__ == "__main__":
    sys.exit(main())
