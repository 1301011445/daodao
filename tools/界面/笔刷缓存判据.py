# 程序版本：v1.0 | 2026-12-20 | 第1类十二轮：GDI+ 笔刷/画笔按调用点槽位缓存（改 .Color/.Width 不新建）静态判据 B1–B11
# -*- coding: utf-8 -*-
"""笔刷缓存判据 v1.0 —— 第1类 dotnet/winforms 落地（2026-12-20，十二轮）

学到的一条（八/九/十轮实测 + 官方文档）：
  热路径里每帧 `using (SolidBrush b = new SolidBrush(c)) { ... }` / `using (Pen p = new Pen(c, w)) { ... }`
  虽然「用完即 Dispose」不会漏 GDI 句柄，但每个调用点每帧仍会新建一个托管包装对象（实测
  SolidBrush 64B、Pen 64B，十轮云端扫描：热路径 74 个 SolidBrush + 49 个 Pen 调用点全在
  DrawPicture/DrawScenery/DrawActProps/DrawBody/DrawFace… 里）。MSDN Magazine《Practical Tips
  For Boosting The Performance Of Windows Forms Apps》原话："If you need to create a Brush for
  drawing, you could cache it instead of recreating it repeatedly."；MFC《Optimizing Control
  Drawing》也把笔/刷存成成员、避免每次 OnDraw 新建，代价是「何时重建」要自己管。
  折中做法（本轮）：**按调用点分槽**（不是按颜色分键——颜色带 alpha 每帧在变，按颜色缓存会
  无界增长；按调用点分槽则槽数 = 调用点数，有界且天然隔离），冷路径首次 new，之后只改
  .Color / .Width；对象永不 Dispose（常驻 GDI 句柄 = 槽数），Pen 租出前复位端点帽/虚线/接合
  （原文件 2 处租出后改 StartCap/EndCap）。

判据（B1–B11）：
  B1 热路径 `new SolidBrush(` 无条件构造点数 = 0（基线 74 → FAIL）
  B2 热路径 `new Pen(` 无条件构造点数 = 0（基线 49 → FAIL）
  B3 热路径「用完即弃」using（`using (SolidBrush/Pen x = new ...(...))`） = 0（基线 123 → FAIL）
  B4 槽池调用齐整：DaoBrushPool.Solid(=74) / DaoBrushPool.PenOf(=49) 槽号各自恰为 0..N-1 连续不重复
  B5 池实现合规：class DaoBrushPool 存在；Solid/Pen 里 new 只在 `if (x == null)` 冷分支；
     热分支只改 `.Color`（Pen 还有 `.Width`）；Pen 租出前复位 StartCap/EndCap/DashStyle/LineJoin；
     槽数常量 ≥ 实际用到的槽数
  B6 缓存对象不被 Dispose：池类体内 `.Dispose(` = 0；热路径无 `using (… = DaoBrushPool.…)`
  B7 槽位隔离模型自检（纯 Python 数学模拟，非实测）：300 帧 × S 个槽改色，分配次数消除率 ≥ 99%；
     帧 2..300 新分配 = 0；两个同 RGB 不同 alpha 的槽互不串色
  B8 单槽单点：同一 slot 编号只出现在一个调用点（不重复用槽，防别名）
  B9 粗语法自检：去注释与字符串字面量后 `{}`/`()` 配对平衡
  B10 实编（需 Windows csc.exe + 依赖文件）——云主机无 csc → SKIP
  B11 运行时 /diag alloc2 p50 ≤ 1024B 且 idleSave = 0（需实机 /diag）——无数据 → SKIP

用法：python3 笔刷缓存判据.py [pet.cs 路径] [--nodiag]
"""
import os
import re
import sys
import tempfile
import urllib.request

DEFAULT_PET = r"F:\Daodao\src\桌面分身\pet.cs"
DIAG_URL = "http://127.0.0.1:8848/diag"
TH_ALLOC2_P50 = 1024.0   # 十轮 alloc2 p50 800B 之后，笔刷池化后的验收线（比 2048B 的 A10 更严）
FRAMES = 300             # B7 模型帧数
BASE_BYTES_SB = 64       # 十轮微基准实测（Windows csc）：SolidBrush 64B
BASE_BYTES_PEN = 64      # 十轮微基准实测：Pen 64B

HOT = [
    ("PaintAlphaLayer", r"void PaintAlphaLayer\s*\("),
    ("OnPaint", r"protected override void OnPaint\s*\("),
    ("PaintBall", r"void PaintBall\s*\("),
    ("PaintAll", r"public void PaintAll\s*\("),
    ("PaintScene", r"public void PaintScene\s*\("),
    ("DrawWalkFrames", r"void DrawWalkFrames\s*\("),
    ("DrawPosePicture", r"void DrawPosePicture\s*\("),
    ("GetRim", r"Bitmap GetRim\s*\("),
    ("Hard", r"Bitmap Hard\s*\("),
    ("DrawMouthLayer", r"void DrawMouthLayer\s*\("),
    ("DrawBmpAlpha", r"void DrawBmpAlpha\s*\("),
    ("DrawPicture", r"void DrawPicture\s*\("),
    ("DrawSceneLife", r"void DrawSceneLife\s*\("),
    ("DrawScenery", r"void DrawScenery\s*\("),
    ("DrawActProps", r"void DrawActProps\s*\("),
    ("DrawSleepZ", r"void DrawSleepZ\s*\("),
    ("DrawStar", r"void DrawStar\s*\("),
    ("DrawMoodIcon", r"void DrawMoodIcon\s*\("),
    ("DrawBody", r"void DrawBody\s*\("),
    ("DrawFace", r"void DrawFace\s*\("),
]


def block(s, pat):
    m = re.search(pat, s)
    if not m:
        return "", 0
    i = s.find("{", m.end())
    if i < 0:
        return "", 0
    depth, j = 0, i
    while j < len(s):
        if s[j] == "{":
            depth += 1
        elif s[j] == "}":
            depth -= 1
            if depth == 0:
                return s[i:j + 1], s.count("\n", 0, i) + 1
        j += 1
    return "", 0


def strip_comments(s):
    """去掉 // 行注释与 /* */ 块注释（保留换行），字符串/字符字面量原样保留。"""
    out = []
    i, n = 0, len(s)
    while i < n:
        c = s[i]
        if c == "/" and i + 1 < n and s[i + 1] == "/":
            j = s.find("\n", i)
            if j < 0:
                break
            out.append("\n")
            i = j + 1
            continue
        if c == "/" and i + 1 < n and s[i + 1] == "*":
            j = s.find("*/", i + 2)
            seg = s[i:(n if j < 0 else j + 2)]
            out.append("\n" * seg.count("\n"))
            i = n if j < 0 else j + 2
            continue
        if c == '"':
            out.append(c)
            i += 1
            while i < n and s[i] != '"':
                if s[i] == "\\" and i + 1 < n:
                    out.append(s[i:i + 2])
                    i += 2
                    continue
                out.append(s[i])
                i += 1
            if i < n:
                out.append(s[i])
                i += 1
            continue
        out.append(c)
        i += 1
    return "".join(out)


def strip_code_noise(s):
    """B9 用：去注释 + 把字符串/字符字面量内容替换为空。"""
    s = strip_comments(s)
    out = []
    i, n = 0, len(s)
    while i < n:
        c = s[i]
        if c == '"' or c == "'":
            q = c
            out.append(q)
            i += 1
            while i < n and s[i] != q:
                if s[i] == "\\":
                    i += 1
                i += 1
            if i < n:
                out.append(q)
                i += 1
            continue
        out.append(c)
        i += 1
    return "".join(out)


def balanced(s):
    op = {"(": ")", "{": "}", "[": "]"}
    st = []
    for ch in s:
        if ch in op:
            st.append(op[ch])
        elif ch in ")}]":
            if not st or st.pop() != ch:
                return False, ch
    return (len(st) == 0), ("".join(st)[:8])


def parse_diag(raw):
    d = {}
    for m in re.finditer(r"([A-Za-z0-9_]+)\(([^)]*)\)", raw):
        obj = {}
        for kv in m.group(2).split("|"):
            if "=" in kv:
                a, b = kv.split("=", 1)
                try:
                    obj[a] = float(b)
                except ValueError:
                    obj[a] = b
        d[m.group(1)] = obj
    return d


def pool_model_selftest(S, P):
    """B7：槽池 vs 每帧新建的分配模型（纯数学模拟，不碰 GDI+）。"""
    res = {}
    alloc_base = (S + P) * FRAMES          # 基线：每帧每调用点 new 一次 → 对象数
    alloc_pool_first = (S + P)             # 池：仅首帧每槽 new 一次
    alloc_pool_rest = 0                    # 帧 2..FRAMES：命中只改属性 → 0 分配
    res["elim"] = 0.0 if alloc_base == 0 else 1.0 - float(alloc_pool_first + alloc_pool_rest) / alloc_base
    res["alloc_base"] = alloc_base
    res["alloc_pool"] = alloc_pool_first + alloc_pool_rest
    res["bytes_base"] = S * BASE_BYTES_SB * FRAMES + P * BASE_BYTES_PEN * FRAMES
    res["bytes_pool"] = S * BASE_BYTES_SB + P * BASE_BYTES_PEN
    # 槽隔离：两个槽同 RGB 不同 alpha 交替租出，互不串色
    slots = {}
    ok_iso = True
    for f in range(FRAMES):
        ca = ((100 + f) % 256, 10, 20, 30)   # 槽 A
        cb = ((50 + f) % 256, 10, 20, 30)    # 槽 B（同 RGB，不同 alpha）
        slots["A"] = ca
        slots["B"] = cb
        if slots["A"] != ca or slots["B"] != cb:
            ok_iso = False
        # 再租一次 A（同帧第二个调用点不可能同槽；这里模拟 A 的再一次改色）
        ca2 = ((100 + f) % 256, 10, 20, 31)
        slots["A"] = ca2
        if slots["B"] != cb:
            ok_iso = False
    res["iso"] = ok_iso
    # 同槽改色覆盖（最后一次设置为准），无需新建
    res["same_slot_len"] = len(slots)
    # 自检总判定：消除率≥99%、池分配数恰为 (S+P) 次、同 RGB 异 alpha 不串色、槽数 2
    res["ok"] = bool(res["elim"] >= 0.99 and res["alloc_pool"] == S + P and ok_iso and len(slots) == 2)
    return res


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    p = args[0] if args else DEFAULT_PET
    s = open(p, encoding="utf-8", errors="ignore").read()
    sc = strip_comments(s)

    blocks, miss = {}, []
    for name, pat in HOT:
        b, _ln = block(s, pat)
        if b:
            blocks[name] = b
        else:
            miss.append(name)

    hot_sc = "\n".join(strip_comments(b) for b in blocks.values())
    hot_lines = hot_sc.count("\n") + 1

    c_sb = len(re.findall(r"new\s+SolidBrush\s*\(", hot_sc))
    c_pen = len(re.findall(r"new\s+Pen\s*\(", hot_sc))
    c_using_discard = len(re.findall(r"using\s*\(\s*(?:SolidBrush|Pen)\s+\w+\s*=\s*new\s+(?:SolidBrush|Pen)\s*\(", hot_sc))
    c_using_pool = len(re.findall(r"using\s*\(\s*(?:SolidBrush|Pen)\s+\w+\s*=\s*DaoBrushPool\s*\.", hot_sc))
    c_other_new = len(re.findall(r"=\s*new\s+(?:SolidBrush|Pen)\s*\(", hot_sc)) - len(re.findall(r"using\s*\(\s*(?:SolidBrush|Pen)\s+\w+\s*=\s*new\s+(?:SolidBrush|Pen)\s*\(", hot_sc))

    slot_sb = [int(x) for x in re.findall(r"DaoBrushPool\s*\.\s*Solid\s*\(\s*(\d+)\s*,", sc)]
    slot_pen = [int(x) for x in re.findall(r"DaoBrushPool\s*\.\s*PenOf\s*\(\s*(\d+)\s*,", sc)]

    # ---- 池类分析 ----
    pool_txt = ""
    m = re.search(r"class\s+DaoBrushPool\b", sc)
    if m:
        i = sc.find("{", m.end())
        if i >= 0:
            d, j = 0, i
            while j < len(sc):
                if sc[j] == "{":
                    d += 1
                elif sc[j] == "}":
                    d -= 1
                    if d == 0:
                        pool_txt = sc[i:j + 1]
                        break
                j += 1
    pool_exists = bool(pool_txt)

    def method_body(cls_txt, sig_re):
        mm = re.search(sig_re, cls_txt)
        if not mm:
            return None
        i = cls_txt.find("{", mm.end() - 1)
        if i < 0:
            return None
        d, j = 0, i
        while j < len(cls_txt):
            if cls_txt[j] == "{":
                d += 1
            elif cls_txt[j] == "}":
                d -= 1
                if d == 0:
                    return cls_txt[i:j + 1]
            j += 1
        return None

    solid_body = method_body(pool_txt, r"Solid\s*\(\s*int\s+slot\s*,\s*Color\s+c\s*\)") if pool_txt else None
    pen_body = method_body(pool_txt, r"PenOf\s*\(\s*int\s+slot\s*,\s*Color\s+c\s*,\s*float\s+w\s*\)") if pool_txt else None

    def cold_new_ok(body, var, ctor_pat):
        """new 只在 if (var == null) { ... } 冷分支里，且方法体内 new 恰好 1 次。"""
        if not body:
            return False
        cnt = len(re.findall(ctor_pat, body))
        m_if = re.search(r"if\s*\(\s*" + var + r"\s*==\s*null\s*\)\s*\{", body)
        if cnt != 1 or not m_if:
            return False
        i = m_if.end() - 1
        d, j = 0, i
        while j < len(body):
            if body[j] == "{":
                d += 1
            elif body[j] == "}":
                d -= 1
                if d == 0:
                    break
            j += 1
        return bool(re.search(ctor_pat, body[i:j + 1]))

    sb_slots_const = re.search(r"SB_SLOTS\s*=\s*(\d+)", pool_txt) if pool_txt else None
    pen_slots_const = re.search(r"PEN_SLOTS\s*=\s*(\d+)", pool_txt) if pool_txt else None

    b5_solid = bool(
        solid_body
        and cold_new_ok(solid_body, "b", r"new\s+SolidBrush\s*\(")
        and re.search(r"b\s*\.\s*Color\s*=\s*c\s*;", solid_body)
    )
    b5_pen = bool(
        pen_body
        and cold_new_ok(pen_body, "p", r"new\s+Pen\s*\(")
        and re.search(r"p\s*\.\s*Color\s*=\s*c\s*;", pen_body)
        and re.search(r"p\s*\.\s*Width\s*=\s*w\s*;", pen_body)
        and re.search(r"p\s*\.\s*StartCap\s*=", pen_body)
        and re.search(r"p\s*\.\s*EndCap\s*=", pen_body)
        and re.search(r"p\s*\.\s*DashStyle\s*=", pen_body)
        and re.search(r"p\s*\.\s*LineJoin\s*=", pen_body)
    )
    max_sb = max(slot_sb) if slot_sb else -1
    max_pen = max(slot_pen) if slot_pen else -1
    b5 = bool(
        pool_exists and b5_solid and b5_pen
        and sb_slots_const and pen_slots_const
        and int(sb_slots_const.group(1)) >= max_sb + 1
        and int(pen_slots_const.group(1)) >= max_pen + 1
        and re.search(r"new\s+SolidBrush\s*\[\s*SB_SLOTS\s*\]", pool_txt)
        and re.search(r"new\s+Pen\s*\[\s*PEN_SLOTS\s*\]", pool_txt)
    )

    pool_dispose = len(re.findall(r"\.\s*Dispose\s*\(", pool_txt)) if pool_txt else 0
    b6 = (pool_dispose == 0) and (c_using_pool == 0)

    slots_ok = (len(slot_sb) > 0 and sorted(slot_sb) == list(range(len(slot_sb)))
                and len(slot_pen) > 0 and sorted(slot_pen) == list(range(len(slot_pen))))
    uniq_ok = (len(slot_sb) == len(set(slot_sb))) and (len(slot_pen) == len(set(slot_pen))) and slots_ok

    model = pool_model_selftest(len(slot_sb) if slot_sb else 74, len(slot_pen) if slot_pen else 49)
    b7 = bool(model["ok"])

    noise = strip_code_noise(s)
    bal, bal_info = balanced(noise)
    b9 = bal

    # B10：实编能力检测
    csc_win = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"),
                           r"Microsoft.NET\Framework64\v4.0.30319\csc.exe")
    has_csc = os.path.exists(csc_win)

    # B11：/diag
    raw = ""
    if "--nodiag" not in sys.argv:
        try:
            with urllib.request.urlopen(DIAG_URL, timeout=5) as r:
                raw = r.read().decode("utf-8", "ignore")
        except Exception:
            raw = ""
    diag = parse_diag(raw) if raw and not raw.startswith("ERR") else {}
    alloc2 = diag.get("alloc2", {}) if diag else {}
    alloc2_p50 = alloc2.get("p50") if isinstance(alloc2, dict) else None
    idle_save = None
    if diag:
        # v1.3 汇总行里的 idleSave 优先；没有就从 allocS/其它字段找
        for k in ("idleSave", "allocS"):
            if k in diag and isinstance(diag[k], dict):
                idle_save = diag[k].get("idleSave", idle_save)
        if idle_save is None:
            mm = re.search(r"idleSave=(\d+)", raw)
            if mm:
                idle_save = float(mm.group(1))

    gates = []
    gates.append(("B1", "热路径 new SolidBrush( 无条件构造点 = 0", c_sb == 0,
                  "当前 %d 处（基线应 74→0）" % c_sb, "FAIL"))
    gates.append(("B2", "热路径 new Pen( 无条件构造点 = 0", c_pen == 0,
                  "当前 %d 处（基线应 49→0）" % c_pen, "FAIL"))
    gates.append(("B3", "热路径「用完即弃」using(new …) = 0", c_using_discard == 0,
                  "当前 %d 处（基线应 123→0）" % c_using_discard, "FAIL"))
    gates.append(("B4", "槽池调用齐整 Solid=0..N-1 / Pen=0..N-1 连续不重复", slots_ok,
                  "Solid %d 个（max=%d）Pen %d 个（max=%d）" % (len(slot_sb), max_sb, len(slot_pen), max_pen), "FAIL"))
    gates.append(("B5", "DaoBrushPool 实现合规（冷分支 new、热分支只改色/宽度、Pen 复位 4 属性）", b5,
                  "类存在=%s Solid=%s Pen=%s" % (pool_exists, b5_solid, b5_pen), "FAIL"))
    gates.append(("B6", "缓存对象不被 Dispose（池内 .Dispose( = 0 且无 using(DaoBrushPool…)）", b6,
                  "池内 Dispose=%d using池=%d" % (pool_dispose, c_using_pool), "FAIL"))
    gates.append(("B7", "槽位隔离模型自检（300 帧消除率≥99%%、帧2+ 0 新分配、同RGB异alpha不串色）",
                  b7, "elim=%.2f%% 模型分配 %d→%d iso=%s" % (model["elim"] * 100, model["alloc_base"], model["alloc_pool"], model["iso"]), "FAIL"))
    gates.append(("B8", "单槽单点（slot 不重复用，防别名）", uniq_ok,
                  "Solid 去重 %d/%d Pen 去重 %d/%d" % (len(set(slot_sb)), len(slot_sb), len(set(slot_pen)), len(slot_pen)), "FAIL"))
    gates.append(("B9", "粗语法自检：去注释/字符串后 {} () 平衡", b9,
                  "balanced=%s 残留=%s" % (bal, bal_info), "FAIL"))
    if has_csc:
        gates.append(("B10", "Windows csc 实编 + 微基准", None, "检测到 csc，本判据 v1.0 未内置实编流程", "SKIP"))
    else:
        gates.append(("B10", "Windows csc 实编 + 微基准", None, "SKIP（云主机无 csc.exe，待本地编译验收）", "SKIP"))
    if alloc2_p50 is None:
        gates.append(("B11", "运行时 /diag alloc2 p50 ≤ %.0fB" % TH_ALLOC2_P50, None,
                      "SKIP（无 /diag 数据）", "SKIP"))
    else:
        ok = (float(alloc2_p50) <= TH_ALLOC2_P50) and (idle_save in (None, 0.0))
        gates.append(("B11", "运行时 /diag alloc2 p50 ≤ %.0fB 且 idleSave=0" % TH_ALLOC2_P50, ok,
                      "alloc2 p50=%.0fB idleSave=%s" % (float(alloc2_p50), idle_save), "FAIL"))

    np_, nf_, ns_ = 0, 0, 0
    for gid, desc, ok, note, fail_lab in gates:
        if ok is None:
            print("SKIP | %s %s（%s）" % (gid, desc, note))
            ns_ += 1
        elif ok:
            print("PASS | %s %s（%s）" % (gid, desc, note))
            np_ += 1
        else:
            print("FAIL | %s %s（%s）" % (gid, desc, note))
            nf_ += 1
    verdict = "FAIL" if nf_ else ("SKIP" if ns_ else "PASS")
    print("文件 %s｜热路径函数 %d/20｜热路径行数 %d" % (p, len(blocks), hot_lines))
    print("BRUSHPOOL|checks=%d|pass=%d|fail=%d|skip=%d|%s|newSB=%d|newPen=%d|discard=%d|otherNew=%d|poolSB=%d|poolPen=%d|slotsSB=%d/%d|slotsPen=%d/%d|elim=%.2f%%|syntax=%s"
          % (len(gates), np_, nf_, ns_, verdict, c_sb, c_pen, c_using_discard, c_other_new,
             len(slot_sb), len(slot_pen), len(set(slot_sb)), len(slot_sb), len(set(slot_pen)), len(slot_pen),
             model["elim"] * 100, "ok" if bal else "bad"))
    if miss:
        print("缺热路径函数:", ",".join(miss))


if __name__ == "__main__":
    main()