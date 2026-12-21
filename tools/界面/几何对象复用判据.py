# 程序版本：v1.0 | 2026-12-21 | 第1类十三轮：GDI+ 几何/字体/矩阵对象按调用点复用 静态判据 C1–C15
# -*- coding: utf-8 -*-
"""几何对象复用判据 v1.0 —— 第1类 dotnet/winforms 落地（2026-12-21，十三轮）

学到的一条（官方文档 + 本机 csc 微基准实测）：
  十二轮把 SolidBrush(74) / Pen(49) 两个「可改色复用」的类做了调用点槽位池。同一思路对
  GDI+ 里剩下的三类对象要分开判：
    1) GraphicsPath（热路径 8 处，实测 32B/次）：官方提供 Reset()——「Empties the PathPoints
       and PathTypes arrays and sets the FillMode to Alternate」（GraphicsPath 文档；Win32
       GdipResetPath 同义）。可以在调用点分槽复用：冷分支 new 一次，之后每帧 Reset() 再画。
       现在的 8 处全是裸 `new GraphicsPath()`，既不 using 也不 Dispose：既每帧 32B 托管分配，
       又每帧丢一个原生路径对象给终结器。
    2) Font（热路径 3 处，实测 368B/次，是本组最贵的一类）：Font 是 sealed、只读的格式对象
       （字体名/字号/样式都是 get-only），没有可改的属性，只能常驻：静态 readonly 常量
       （12f Bold 一个、15f Bold 一个，后两处同参可共用），进程级常驻、永不 Dispose。
    3) ColorMatrix（1 处，实测 424B）+ ImageAttributes（1 处，实测 144B）：DrawBmpAlpha 每帧
       新建矩阵与属性对象并 ia.Dispose()。ImageAttributes 支持反复 SetColorMatrix（官方示例
       就是先 new ColorMatrix → SetColorMatrix → DrawImage）；ColorMatrix 的 Matrix33 是
       可写属性（alpha 通道缩放）。可各留 1 个 static readonly 单例：每帧只改 Matrix33、
       重调 SetColorMatrix，不再 new、不再 Dispose（Dispose 过就不能再租出，十二轮结论 3）。
  不可/不宜复用的两类（判据只做「守恒」不做「清零」）：
    - LinearGradientBrush（9 处，40B/次）：官方属性表里 Rectangle 是只读的（get-only），
      构造时的矩形每帧随角色位置/尺寸变；LinearColors 虽可写但矩形改不了 → 不能按槽复用。
    - Graphics.FromImage（热路径 4 处，64B/次）：绑定到具体位图，目标位图每帧不同 → 不复用。

判据（C1–C15）：
  C1  热函数齐全 20/20 且绘制调用守恒（FillPath≥8/FillPolygon≥11/DrawString≥4/DrawImage≥17/
      AddBezier≥15/AddArc≥4/AddPolygon≥2/DrawPath≥7）——防「删调用/注释掉骗过计数」
  C2  热路径 `new GraphicsPath(` 计数 = 0（基线 8 → FAIL）
  C3  槽池调用齐整：DaoGeoPool.Path( 恰 8 处，槽号 0..7 连续不重复（基线 0 → FAIL）
  C4  DaoGeoPool.Path(int slot) 实现合规：类存在；PATH_SLOTS 常量 ≥8；方法体内 `new GraphicsPath(`
      恰 1 次且只在 `if (p == null)` 冷分支里；有 `.Reset()`；类体内 `.Dispose(` = 0
  C5  热路径 `new Font(` = 0（基线 3 → FAIL）；DaoGeoPool 有 2 个 static readonly Font
      （Microsoft YaHei 12f Bold / 15f Bold）；热路径 DaoGeoPool.F12B ≥1、F15B ≥2
  C6  热路径 `new ColorMatrix(` = 0 且 `new ImageAttributes(` = 0（基线 1/1 → FAIL）；
      DaoGeoPool 里各有 1 个 static readonly ColorMatrix / ImageAttributes，且方法体里
      有 `.Matrix33 =` 赋值 + `SetColorMatrix(` + `DrawImage(`
  C7  复用对象不被 Dispose：DaoGeoPool 类体 `.Dispose(` = 0；热路径 ImageAttributes 局部变量
      `.Dispose()` = 0（基线 `ia.Dispose();` 1 处 → FAIL）；热路径无 `using (… = DaoGeoPool.…)`
  C8  白名单守恒（不可/不宜复用）：热路径 `new LinearGradientBrush(` = 9、`Graphics.FromImage(` = 4、
      `new Matrix(` = 0；白名单残余字节 ≤ 700B/帧（实测 9×40 + 4×64 = 616B）→ PASS
  C9  十二轮前置（笔刷池已落）：热路径 `new SolidBrush(` = 0、`new Pen(` = 0；
      DaoBrushPool.Solid( = 74（槽 0..73）、PenOf( = 49（槽 0..48）。本机 pet.cs 仍是十二轮前
      基线（74/49/0/0）→ FAIL（如实记录：十二轮补丁只在云端，未落 F 盘）
  C10 复用后热路径残余构造字节 ≤ 700B/帧：当前 = 白名单 616 + 可复用(GP 8×32 + Font 3×368 +
      CM 1×424 + IA 1×144 = 1928) = 2544B/帧 → FAIL
  C11 槽位复用模型自检（纯 Python）：300 帧 × 22 槽：6600 → 22 次（elim 99.67%）；帧 2+ 新分配 0；
      每次租出前 Reset 后路径点数残留 0；两个槽互不串
  C12 本机 csc 微基准实测（调 每帧分配判据.run_bench，GC.GetAllocatedBytesForCurrentThread）：
      GraphicsPath∈[16,128]、Font∈[256,1024]、ColorMatrix∈[128,1024]、ImageAttributes∈[64,512]、
      LinearGradientBrush∈[16,128] → 实测 32 / 368 / 424 / 144 / 40 PASS
  C13 粗语法自检：去注释与字符串字面量后 `{}`/`()`/`[]` 配对平衡
  C14 平凡解排除（--selftest）：空源 / 只有签名没有热函数 / 把热路径 new 全删的伪造源 三种退化
      解 judge() 必须 FAIL；真实源正常判定
  C15 实机验证（编译 exe、截帧 A/B、/diag alloc2 p50）→ 本轮只做学习与判据不改 exe/apk → SKIP

用法：python 几何对象复用判据.py [pet.cs 路径] [--nobench]
"""
import importlib.util
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PET = r"F:\Daodao\src\桌面分身\pet.cs"
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

# 热路径 20 个入口（与 每帧分配判据.py / 笔刷缓存判据.py 同口径）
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

# 2026-12-21 本机 Windows csc 实测（C12 会复测并写回）
BYTES = dict(LGB=40, GP=32, Font=368, CM=424, IA=144, GFI=64)
BYTES_RANGE = dict(GP=(16, 128), Font=(256, 1024), CM=(128, 1024), IA=(64, 512), LGB=(16, 128))
BENCH_KEYS = dict(GP="GraphicsPath", Font="Font", CM="ColorMatrix",
                  IA="ImageAttributes", LGB="LinearGradientBrush")

WHITELIST_LGB = 9       # 不可复用：Rectangle 只读、每帧矩形不同
WHITELIST_GFI = 4       # 不复用： Graphics 绑定具体位图
TH_LEFT_BYTES = 700.0   # 十三轮完成后热路径残余（仅白名单）上限 B/帧
TH_ELIM = 0.99
FRAMES = 300
SLOTS = 22              # 可复用槽：GP 8 + Font 3 + CM 1 + IA 1（Font 3 处按 2 常量复用，按调用点计 3 槽）

GUARDS = [("FillPath(", 8), ("FillPolygon(", 11), ("DrawString(", 4), ("DrawImage(", 17),
          ("AddBezier(", 15), ("AddArc(", 4), ("AddPolygon(", 2), ("DrawPath(", 7)]


# ---------------- 源码剥壳工具 ----------------
def block(s, pat):
    """按签名正则找到方法体 { ... }（大括号配平）。返回 (body, 起始行号)。"""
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


def brace_block(s, i_open):
    """从 s[i_open]=='{' 起配平返回块文本。"""
    depth, j = 0, i_open
    while j < len(s):
        if s[j] == "{":
            depth += 1
        elif s[j] == "}":
            depth -= 1
            if depth == 0:
                return s[i_open:j + 1]
        j += 1
    return ""


def strip_comments(s):
    """去掉 // 与 /* */ 注释（保留换行）；字符串/字符字面量原样保留。"""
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
    """去注释 + 字符串/字符字面量内容清空（C13 括号自检用）。"""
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


def find_class(sc, name):
    m = re.search(r"class\s+" + name + r"\b", sc)
    if not m:
        return ""
    i = sc.find("{", m.end())
    if i < 0:
        return ""
    return brace_block(sc, i)


def method_body(cls_txt, sig_re):
    mm = re.search(sig_re, cls_txt)
    if not mm:
        return None
    i = cls_txt.find("{", mm.end() - 1)
    if i < 0:
        return None
    return brace_block(cls_txt, i)


def cold_new_ok(body, ctor_pat, var=r"\w+"):
    """方法体内 ctor_pat 恰 1 次，且位于 if (x == null) { ... } 冷分支内。"""
    cnt = len(re.findall(ctor_pat, body))
    if cnt != 1:
        return False, cnt
    m_if = re.search(r"if\s*\(\s*" + var + r"\s*==\s*null\s*\)\s*\{", body)
    if not m_if:
        return False, cnt
    seg = brace_block(body, m_if.end() - 1)
    return bool(re.search(ctor_pat, seg)), cnt


def count(pat, txt):
    return len(re.findall(pat, txt))


# ---------------- 判据本体（不含 C14/C15） ----------------
def judge(src):
    """返回 (gates, metrics)。gates: list of (code, title, ok(None=SKIP), detail)"""
    sc = strip_comments(src)
    blocks, miss = {}, []
    for name, pat in HOT:
        b, _ln = block(src, pat)
        if b:
            blocks[name] = strip_comments(b)
        else:
            miss.append(name)
    hot = "\n".join(blocks.values())
    pool = find_class(sc, "DaoGeoPool")
    pool_exists = bool(pool)
    gates, M = [], {}

    # C1 热函数齐全 + 绘制调用守恒（守卫数按 热路径 + 池类 计：DrawAlpha 里的 DrawImage 迁进池后仍要算数）
    gtxt = hot + ("\n" + pool if pool else "")
    guards_bad = []
    for tok, lo in GUARDS:
        c = count(re.escape(tok), gtxt)
        M["g_" + tok.strip("(")] = c
        if c < lo:
            guards_bad.append("%s=%d<%d" % (tok.strip("("), c, lo))
    c1 = (not miss) and (not guards_bad)
    gates.append(("C1", "热函数齐全 20/20 + 绘制调用守恒（热路径+池类）",
                  c1, "缺=%s 守卫不足=%s" % (miss or "无", guards_bad or "无")))

    # 计数
    n_gp = count(r"new\s+GraphicsPath\s*\(", hot)
    n_lgb = count(r"new\s+LinearGradientBrush\s*\(", hot)
    n_font = count(r"new\s+Font\s*\(", hot)
    n_cm = count(r"new\s+ColorMatrix\s*\(", hot)
    n_ia = count(r"new\s+ImageAttributes\s*\(", hot)
    n_gfi = count(r"Graphics\s*\.\s*FromImage\s*\(", hot)
    n_mx = count(r"new\s+Matrix\s*\(", hot)
    n_sb = count(r"new\s+SolidBrush\s*\(", hot)
    n_pen = count(r"new\s+Pen\s*\(", hot)
    M.update(gp=n_gp, lgb=n_lgb, font=n_font, cm=n_cm, ia=n_ia, gfi=n_gfi,
             matrix=n_mx, sb=n_sb, pen=n_pen)

    # C2
    gates.append(("C2", "热路径 new GraphicsPath( = 0", n_gp == 0, "当前 %d 处（基线 8）" % n_gp))

    # 池类（pool/pool_exists 已在 C1 前取好）
    slots = [int(x) for x in re.findall(r"DaoGeoPool\s*\.\s*Path\s*\(\s*(\d+)\s*,?\s*\)", sc)]
    M["slots"] = len(slots)
    c3 = pool_exists and sorted(slots) == list(range(8))
    gates.append(("C3", "DaoGeoPool.Path 槽号 0..7 齐整（8 处）",
                  c3, "类存在=%s 调用 %d 个%s" % (pool_exists, len(slots),
                                              (" max=%d" % max(slots)) if slots else "")))

    # C4 Path 方法合规
    path_body = method_body(pool, r"GraphicsPath\s+Path\s*\(\s*int\s+slot\s*\)") if pool else None
    slots_const = re.search(r"PATH_SLOTS\s*=\s*(\d+)", pool) if pool else None
    c4 = False
    c4d = "类不存在"
    if pool_exists:
        if not path_body:
            c4d = "Path(int slot) 方法无"
        else:
            ok_new, cnt_new = cold_new_ok(path_body, r"new\s+GraphicsPath\s*\(", r"\w+")
            has_reset = bool(re.search(r"\.Reset\s*\(\s*\)", path_body))
            arr_ok = bool(re.search(r"new\s+GraphicsPath\s*\[\s*(?:PATH_SLOTS|\d+)\s*\]", pool))
            const_ok = bool(slots_const and int(slots_const.group(1)) >= 8)
            dis = count(r"\.Dispose\s*\(", pool)
            c4 = ok_new and has_reset and arr_ok and const_ok and dis == 0
            c4d = "冷分支new=%s Reset=%s 数组=%s 常量=%s Dispose=%d" % (ok_new, has_reset, arr_ok, const_ok, dis)
    gates.append(("C4", "DaoGeoPool.Path 冷分支 new + 复用前 Reset + 不 Dispose", c4, c4d))

    # C5 Font
    f12 = bool(pool and re.search(r"static\s+readonly\s+Font\s+F12B\s*=\s*new\s+Font\s*\(\s*\"Microsoft YaHei\"\s*,\s*12f\s*,\s*FontStyle\.Bold\s*\)", pool))
    f15 = bool(pool and re.search(r"static\s+readonly\s+Font\s+F15B\s*=\s*new\s+Font\s*\(\s*\"Microsoft YaHei\"\s*,\s*15f\s*,\s*FontStyle\.Bold\s*\)", pool))
    use12 = count(r"DaoGeoPool\s*\.\s*F12B\b", hot)
    use15 = count(r"DaoGeoPool\s*\.\s*F15B\b", hot)
    kind = count(r"static\s+readonly\s+Font\s+\w+\s*=", pool) if pool else 0
    c5 = (n_font == 0) and f12 and f15 and kind == 2 and use12 >= 1 and use15 >= 2
    gates.append(("C5", "热路径 new Font( = 0 且两枚常驻 Font 被引用",
                  c5, "newFont=%d F12B=%s F15B=%s 常量数=%d 用12=%d 用15=%d" % (n_font, f12, f15, kind, use12, use15)))

    # C6 CM + IA
    cm_ro = bool(pool and re.search(r"static\s+readonly\s+ColorMatrix\s+\w+\s*=", pool))
    ia_ro = bool(pool and re.search(r"static\s+readonly\s+ImageAttributes\s+\w+\s*=", pool))
    has_apply = False
    if pool:
        mb = method_body(pool, r"void\s+\w+\s*\(\s*Graphics\s+\w+")
        has_apply = bool(mb and re.search(r"\.Matrix33\s*=", mb)
                         and re.search(r"\.SetColorMatrix\s*\(", mb)
                         and re.search(r"\.DrawImage\s*\(", mb))
    c6 = (n_cm == 0) and (n_ia == 0) and cm_ro and ia_ro and has_apply
    gates.append(("C6", "热路径 new ColorMatrix(/ImageAttributes( = 0，池内单例 + Matrix33 + SetColorMatrix + DrawImage",
                  c6, "newCM=%d newIA=%d CM常驻=%s IA常驻=%s 复用方法=%s" % (n_cm, n_ia, cm_ro, ia_ro, has_apply)))

    # C7 不被 Dispose
    pool_dis = count(r"\.Dispose\s*\(", pool) if pool else 0
    local_ia = re.findall(r"ImageAttributes\s+(\w+)\s*=", hot)
    ia_dis = sum(count(r"\b" + re.escape(v) + r"\s*\.\s*Dispose\s*\(", hot) for v in set(local_ia))
    using_pool = count(r"using\s*\([^)]*=\s*DaoGeoPool\s*\.", hot)
    c7 = pool_exists and pool_dis == 0 and ia_dis == 0 and using_pool == 0
    gates.append(("C7", "复用对象不被 Dispose（池内 .Dispose(=0、热路径 ImageAttributes.Dispose()=0、无 using 池对象）",
                  c7, "池Dispose=%d IA局部Dispose=%d using池=%d" % (pool_dis, ia_dis, using_pool)))

    # C8 白名单守恒
    wl_bytes = n_lgb * BYTES["LGB"] + n_gfi * BYTES["GFI"]
    M["wl_bytes"] = wl_bytes
    c8 = (n_lgb == WHITELIST_LGB) and (n_gfi == WHITELIST_GFI) and (n_mx == 0) and (wl_bytes <= TH_LEFT_BYTES)
    gates.append(("C8", "不可/不宜复用白名单守恒（LGB=9、FromImage=4、Matrix=0；残余≤700B/帧）",
                  c8, "LGB=%d FromImage=%d Matrix=%d 残余=%.0fB" % (n_lgb, n_gfi, n_mx, wl_bytes)))

    # C9 十二轮前置
    sb_slots = [int(x) for x in re.findall(r"DaoBrushPool\s*\.\s*Solid\s*\(\s*(\d+)\s*,", sc)]
    pen_slots = [int(x) for x in re.findall(r"DaoBrushPool\s*\.\s*PenOf\s*\(\s*(\d+)\s*,", sc)]
    M["pool_sb"] = len(sb_slots)
    M["pool_pen"] = len(pen_slots)
    c9 = (n_sb == 0 and n_pen == 0 and sorted(sb_slots) == list(range(74))
          and sorted(pen_slots) == list(range(49)))
    gates.append(("C9", "十二轮前置：笔刷池已落（Solid 74 槽 / PenOf 49 槽，热路径 new SolidBrush/Pen = 0）",
                  c9, "newSB=%d newPen=%d Solid槽=%d Pen槽=%d" % (n_sb, n_pen, len(sb_slots), len(pen_slots))))

    # C10 残余构造字节
    reusable = (n_gp * BYTES["GP"] + n_font * BYTES["Font"] + n_cm * BYTES["CM"] + n_ia * BYTES["IA"])
    now_bytes = wl_bytes + reusable
    M["reusable_bytes"] = reusable
    M["now_bytes"] = now_bytes
    after = wl_bytes if (n_gp == 0 and n_font == 0 and n_cm == 0 and n_ia == 0) else None
    c10 = (after is not None) and (after <= TH_LEFT_BYTES)
    gates.append(("C10", "复用后热路径残余构造字节 ≤700B/帧",
                  c10, "当前 %.0fB（白名单 %.0f + 可复用 %.0f）" % (now_bytes, wl_bytes, reusable)))

    # C11 模型自检
    base = SLOTS * FRAMES
    pooled = SLOTS
    elim = 1.0 - pooled / base
    frames_after_first_new = 0
    residual_pts = 0
    slots_state = {}
    for f in range(FRAMES):
        for sid in range(SLOTS):
            if sid not in slots_state:          # 冷分支：首次 new
                slots_state[sid] = []
                if f > 0:
                    frames_after_first_new += 1
            else:
                slots_state[sid] = []            # 复用前 Reset：清空 PathPoints/PathTypes
            slots_state[sid].extend([(f, k) for k in range(3)])   # 本帧 AddBezier 等
            if any(p[0] != f for p in slots_state[sid]):
                residual_pts += 1
            # 本帧用完不清：下一帧租出时 Reset 保证残留 0
    c11 = (elim >= TH_ELIM) and (pooled == SLOTS) and (frames_after_first_new == 0) and (residual_pts == 0)
    M["elim"] = elim * 100.0
    gates.append(("C11", "槽位复用模型自检（300 帧×22 槽：6600→22，elim≥99%，帧2+ 新分配 0，Reset 残留 0）",
                  c11, "base=%d pooled=%d elim=%.2f%% 帧2+新分配=%d 残留=%d" % (base, pooled, elim * 100, frames_after_first_new, residual_pts)))

    # C13 粗语法（C12 在 main 里加）
    okb, ch = balanced(strip_code_noise(sc))
    gates.append(("C13", "粗语法自检：去注释去字符串后括号配对平衡", okb, "ok=%s %s" % (okb, "" if okb else ch)))

    return gates, M


def run_bench():
    """调用 每帧分配判据.py 的 csc 微基准（同一套实测口径）。"""
    p = os.path.join(HERE, "每帧分配判据.py")
    if not os.path.exists(p):
        return None, "找不到 每帧分配判据.py"
    spec = importlib.util.spec_from_file_location("framealloc_bench", p)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except Exception as e:
        return None, "导入微基准失败 %s" % e
    try:
        dct, err = mod.run_bench()
    except Exception as e:
        return None, "微基准异常 %s" % e
    if not dct:
        return None, err or "微基准无输出"
    return dct, ""


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    nobench = "--nobench" in sys.argv
    p = args[0] if args else DEFAULT_PET
    if not os.path.exists(p):
        print("找不到源文件：%s" % p)
        sys.exit(2)
    src = open(p, encoding="utf-8", errors="ignore").read()

    gates, M = judge(src)
    g13 = gates.pop()          # 暂存 C13，等 C12 算完按编号顺序放回

    # C12 微基准
    if nobench:
        gates.append(("C12", "csc 微基准实测字节落在预算区间", None, "SKIP（--nobench）"))
    else:
        dct, err = run_bench()
        if dct is None:
            gates.append(("C12", "csc 微基准实测字节落在预算区间", None, "SKIP（%s）" % err))
        else:
            meas, bad = {}, []
            for k, key in BENCH_KEYS.items():
                try:
                    v = int(float(dct.get(key, "-1")))
                except Exception:
                    v = -1
                meas[k] = v
                lo, hi = BYTES_RANGE[k]
                if not (lo <= v <= hi):
                    bad.append("%s=%d 不在[%d,%d]" % (key, v, lo, hi))
            if not bad:
                # 用本机复测值驱动字节核算（与 BYTES 表同值不回写符号）
                for k in BYTES:
                    if meas.get(k, -1) > 0:
                        BYTES[k] = meas[k]
            gates.append(("C12", "csc 微基准实测字节落在预算区间",
                          len(bad) == 0,
                          "GP=%s Font=%s CM=%s IA=%s LGB=%s%s" % (
                              meas.get("GP"), meas.get("Font"), meas.get("CM"),
                              meas.get("IA"), meas.get("LGB"),
                              "" if not bad else " 越界:" + ";".join(bad))))
    gates.append(g13)          # C13 按编号放回

    # C14 平凡解排除：三种退化解必须 FAIL
    real_fail = any((g[2] is False) for g in gates)
    trivials = []
    trivials.append(("空源", ""))
    trivials.append(("只有签名没有热函数", "class P { void DrawMoodIcon() { } }"))
    fake = re.sub(r"new\s+(GraphicsPath|Font|ColorMatrix|ImageAttributes|LinearGradientBrush)\s*\(",
                  r"// removed $1(", strip_comments(src))
    trivials.append(("删掉热路径 new 的伪造源", fake))
    triv_ok, triv_d = [], []
    for nm, ts in trivials:
        tg, _tm = judge(ts)
        isfail = any((g[2] is False) for g in tg)
        triv_ok.append(isfail)
        triv_d.append("%s:%s" % (nm, "FAIL" if isfail else "误PASS"))
    gates.append(("C14", "平凡解排除：空源/空壳/删 new 伪造源 三种退化解必须 FAIL",
                  all(triv_ok), "；".join(triv_d) + ("；真实源判定=%s" % ("FAIL" if real_fail else "PASS"))))

    # C15 实机（本轮不改 exe/apk）
    gates.append(("C15", "实机验证（编译 exe + 截帧 A/B + /diag alloc2 p50）", None,
                  "SKIP（本轮只做学习与判据，不改 exe/apk、不落补丁）"))

    # 输出
    for code, title, ok, detail in gates:
        tag = "SKIP" if ok is None else ("PASS" if ok else "FAIL")
        print("%s | %s %s（%s）" % (tag, code, title, detail))

    npass = sum(1 for g in gates if g[2] is True)
    nfail = sum(1 for g in gates if g[2] is False)
    nskip = sum(1 for g in gates if g[2] is None)
    verdict = "FAIL" if nfail else ("PASS" if nskip == 0 else "SKIP")
    print("GEOREUSE|checks=%d|pass=%d|fail=%d|skip=%d|%s|gp=%d|lgb=%d|font=%d|cm=%d|ia=%d|gfi=%d|matrix=%d|solid=%d|pen=%d|poolSolid=%d|poolPen=%d|bytesNow=%.0f|bytesReusable=%.0f|bytesWhite=%.0f|elim=%.2f%%|slots=%d"
          % (len(gates), npass, nfail, nskip, verdict, M["gp"], M["lgb"], M["font"], M["cm"], M["ia"],
             M["gfi"], M["matrix"], M["sb"], M["pen"], M["pool_sb"], M["pool_pen"],
             M["now_bytes"], M["reusable_bytes"], M["wl_bytes"], M["elim"], M["slots"]))
    sys.exit(1 if nfail else 0)


if __name__ == "__main__":
    main()