# 程序版本：v0.2 | 2026-12-14 | 分层：W3 只判热路径(原口径把事件路径也算进去→假 FAIL)；新增 W6 运行时门槛(/diag)、W7 泵周期约束
# -*- coding: utf-8 -*-
"""重绘判据 v0.2 —— 第1类 dotnet/winforms 落地（2026-12-14）

v0.1 的问题（v231 实测推翻）：
  桌面分身在逐像素 alpha 模式下，热路径是 RequestPaint -> PaintAlphaLayer（整窗重画
  再 UpdateLayeredWindow），根本不是 Invalidate。v0.1 的 W3「无参 Invalidate 占比≤30%」
  把 23 处事件路径的 Invalidate 全算进去，ratio=100% 判 FAIL——但那是伪缺陷：
  /diag 实测 paint avg 1.5ms、p95 2.6ms、total p95 3.2ms，绘制只占跳动预算的 10%。

v0.2 分层：
  单元层（热路径）：W3 只统计 OnTick / RequestPaint 体内直达的无参 Invalidate；
                    W6 用运行时 /diag 数值说话（paint/total/logic/gc），拿不到数据就 SKIP 不假 PASS
  结构层：          W1 三旗同现、W2 OnPaint 不自刷、W7 泵周期必须显著小于目标帧间隔
  成品层：          W4 抖动密度、W5 WM_ERASEBKGND 契约

W7 的来源是本次 A/B 真数据（同一份代码只改泵周期）：
  周期 10ms：iv p50=11.4 p95=21.9，fps 87.7
  周期 16ms：iv p50=29.1 p95=32.3，fps 34.4   ← 越贴合目标越差
因为 PumpTick 用 busy 丢点，周期贴近目标间隔时丢一次就是整整一帧。

用法：python 重绘判据.py [pet.cs 路径] [--nodiag]
"""
import sys, os, re, json, urllib.request

DEFAULT = r"F:\Daodao\src\桌面分身\pet.cs"
DIAG_URL = "http://127.0.0.1:8848/diag"

# 运行时门槛（依据 v231 实测：paint 1.5/2.6、total 0.8/3.2、logic 0.0/0.1、gc0perK 1.96）
TH_PAINT_P95 = 4.0    # ms
TH_TOTAL_P95 = 6.0    # ms
TH_LOGIC_P95 = 2.0    # ms
TH_GC0_PER_K = 20.0   # 每千帧 gen0 次数


def block(text, header_pat, span=1600):
    m = re.search(header_pat, text)
    if not m:
        return ""
    i = text.find("{", m.end())
    if i < 0:
        return ""
    depth, j = 0, i
    while j < len(text) and j - i < span * 4:
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return text[i:j + 1]
        j += 1
    return text[i:i + span]


def parse_diag(s):
    """diag 里 iv(n=300|avg=..|p95=..) 括号内也有 |，不能先 split('|')"""
    d = {}
    for m in re.finditer(r"([A-Za-z0-9_]+)\(([^)]*)\)", s):
        k, body = m.group(1), m.group(2)
        obj = {}
        for kv in body.split("|"):
            if "=" in kv:
                a, b = kv.split("=", 1)
                try:
                    obj[a] = float(b)
                except ValueError:
                    obj[a] = b
        d[k] = obj
    rest = re.sub(r"[A-Za-z0-9_]+\([^)]*\)", "", s)
    for part in rest.split("|"):
        if "=" in part:
            a, b = part.split("=", 1)
            d[a] = b.strip()
    return d


def fetch_diag():
    try:
        with urllib.request.urlopen(DIAG_URL, timeout=5) as r:
            return r.read().decode("utf-8", "ignore")
    except Exception as e:
        return "ERR %s" % e


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    nodiag = "--nodiag" in sys.argv
    p = args[0] if args else DEFAULT
    s = open(p, encoding="utf-8", errors="ignore").read()
    n_lines = s.count("\n") + 1

    # 结构层 W1
    setstyle = "\n".join(re.findall(r"SetStyle\s*\([^;]*;", s))
    has_user = "UserPaint" in setstyle
    has_buf = ("OptimizedDoubleBuffer" in setstyle) or ("ControlStyles.DoubleBuffer" in setstyle)
    has_all = "AllPaintingInWmPaint" in setstyle
    w1 = has_user and has_buf and has_all

    # 结构层 W2
    paint = block(s, r"protected\s+override\s+void\s+OnPaint(B|Background)?\s*\(")
    bad2 = len(re.findall(r"\bInvalidate\s*\(|\bUpdate\s*\(\s*\)", paint))
    w2 = bad2 == 0

    # 单元层 W3：热路径里只允许 1 处无参 Invalidate，且必须在 alpha 分支 return 之后（降级专用）。
    # 老口径「比例≤30%」对这里永远 FAIL：降级路径本来就该全窗刷，不是缺陷。
    hot = block(s, r"void\s+OnTick\s*\(") + block(s, r"void\s+RequestPaint\s*\(")
    hot_all = len(re.findall(r"\bInvalidate\s*\(\s*\)", hot))
    hot_arg = len(re.findall(r"\bInvalidate\s*\(\s*[^\)]", hot))
    rp = block(s, r"void\s+RequestPaint\s*\(")
    i_paint = rp.find("PaintAlphaLayer()")
    i_ret = rp.find("return;", i_paint + 1) if i_paint >= 0 else -1
    i_inv = rp.find("Invalidate()")
    guarded = (i_paint >= 0 and i_ret > i_paint and i_inv > i_ret)
    w3 = hot_arg == 0 and hot_all <= 1 and guarded
    hot_ratio = (hot_all / (hot_all + hot_arg) * 100) if (hot_all + hot_arg) else 0.0

    # 成品层 W4（全文件抖动密度）
    inv_all = len(re.findall(r"\bInvalidate\s*\(\s*\)", s))
    inv_arg = len(re.findall(r"\bInvalidate\s*\(\s*[^\)]", s))
    total = inv_all + inv_arg
    per_k = total / (n_lines / 1000.0) if n_lines else 0
    w4 = per_k <= 6

    # 成品层 W5
    erase = len(re.findall(r"WM_ERASEBKGND|0x0014|0x14\b", s))
    w5 = erase == 0 or has_all

    # 单元层 W6：运行时
    diag = {}
    raw = "" if nodiag else fetch_diag()
    if raw and not raw.startswith("ERR"):
        diag = parse_diag(raw)
        w6 = (diag.get("paint", {}).get("p95", 999) <= TH_PAINT_P95
              and diag.get("total", {}).get("p95", 999) <= TH_TOTAL_P95
              and diag.get("logic", {}).get("p95", 999) <= TH_LOGIC_P95
              and float(diag.get("gc0perK", 999)) <= TH_GC0_PER_K)
        w6_state = "PASS" if w6 else "FAIL"
    else:
        w6 = None
        w6_state = "SKIP"

    # 结构层 W7：泵周期 vs 目标帧间隔
    # 注意 static int dgIntervalMs = 0; 的声明排在前面，不能取到那个 0
    m_int = re.search(r"dgIntervalMs\s*=\s*([1-9]\d*)", s)
    m_pump = re.search(r"new\s+System\.Threading\.Timer\s*\(\s*PumpTick\s*,[^;]*?\)\s*;", s)
    interval = int(m_int.group(1)) if m_int else 0
    pump_ms = None
    if m_pump:
        nums = re.findall(r",\s*(\d+)\s*,", m_pump.group(0))
        if nums:
            pump_ms = int(nums[-1])
    if pump_ms and interval:
        w7 = pump_ms <= interval * 0.7
        w7_txt = "泵=%dms 目标=%dms 阈值≤%.1fms" % (pump_ms, interval, interval * 0.7)
    else:
        w7 = None
        w7_txt = "未取到泵周期"

    print("文件 %s｜%d 行" % (p, n_lines))
    print("  SetStyle 段：UserPaint=%s Buffer=%s AllPaintingInWmPaint=%s" % (has_user, has_buf, has_all))
    print("  OnPaint 内 Invalidate/Update 次数=%d" % bad2)
    print("  热路径(OnTick/RequestPaint) 无参 Invalidate=%d 有参=%d 占比=%.0f%%" % (hot_all, hot_arg, hot_ratio))
    print("  全文件 无参=%d 有参=%d 每千行=%.2f" % (inv_all, inv_arg, per_k))
    if diag:
        print("  运行时 paint p95=%.1f total p95=%.1f logic p95=%.1f gc0perK=%.2f  [门槛 %.0f/%.0f/%.0f/%.0f]"
              % (diag["paint"]["p95"], diag["total"]["p95"], diag["logic"]["p95"],
                 float(diag["gc0perK"]), TH_PAINT_P95, TH_TOTAL_P95, TH_LOGIC_P95, TH_GC0_PER_K))
    else:
        print("  运行时 取不到 /diag：%s" % (raw[:60] or "跳过"))
    print("  " + w7_txt)

    checks = [
        ("W1 双缓冲三旗同现", w1),
        ("W2 OnPaint 内不自刷", w2),
        ("W3 热路径无参 Invalidate 占比≤30%", w3),
        ("W4 每千行 Invalidate≤6", w4),
        ("W5 WM_ERASEBKGND 与 AllPainting 一致", w5),
        ("W6 运行时 paint/total/logic/gc 门槛", w6),
        ("W7 泵周期≤目标帧间隔70%", w7),
    ]
    ok = sum(1 for _, v in checks if v is True)
    fail = sum(1 for _, v in checks if v is False)
    skip = sum(1 for _, v in checks if v is None)
    for name, v in checks:
        print(("PASS | " if v is True else ("FAIL | " if v is False else "SKIP | ")) + name)
    verdict = "PASS" if fail == 0 and skip == 0 else ("SKIP" if fail == 0 else "FAIL")
    print("REDRAW|lines=%d|hotall=%d|hotratio=%.0f|invall=%d|ratio=%.0f|perK=%.2f|checks=%d|pass=%d|fail=%d|skip=%d|%s"
          % (n_lines, hot_all, hot_ratio, inv_all, (inv_all / total * 100 if total else 0), per_k,
             len(checks), ok, fail, skip, verdict))


if __name__ == "__main__":
    main()
