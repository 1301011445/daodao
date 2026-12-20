# 程序版本：v1.3 | 2026-12-19 | 第1类十一轮：新增 A13 待机主路径 DrawPicture 后半段 GraphicsState Save/Restore 清零；A14 显式逆变换六元齐全（-stTix/-stTiy/-stRot/-wrot/-wpx/-wpy）；保留 v1.2 A1–A12
# -*- coding: utf-8 -*-
"""每帧分配判据 v1.2 —— 第1类 dotnet/winforms 落地（2026-12-19，十轮）

学到的一条（第1类九轮实测，见 乐谱学习_第1类九轮_每帧分配归因与异常热路径.md）：
  「每帧分配」的大头不一定是笔刷：若绘制路径上某个缓存 Bitmap 被 Dispose 掉，
  下一帧访问它的 .Width/.Height 就抛 ArgumentException（GDI+ 报“参数无效”），
  OnPaint catch 里又无条件 File.AppendAllText 写异常栈 —— 异常对象+栈字符串+拼接
  约 20.7KB/帧（实测 alloc p50=20688B，gc0perK 10.5），且错误日志涨到 1.13GB。
  规矩：① GetDisplay() 返回的是 dispCache 缓存对象，调用方不得 Dispose；
        ② OnPaint catch 的异常日志必须限流（≥60s 一次 + 超 1MB 先删）。

判据（A1–A11）：
  A1 运行时 /diag gc0perK ≤ 20（红线，沿用重绘判据 W6 门槛）
  A2 运行时 gen1/gen0 ≤ 15%（短命对象为主，证明确实是 gen0 预算问题）
  A3 微基准：SolidBrush 单次分配 32–128B，且缓存笔刷改 Color 的分配 = 0B
  A4 微基准对照：5 万次新建 brush 触发 gen0 ≥ 1 次，5 万次复用缓存触发 0 次
  A5 源码：绘制热路径“无条件每帧分配点”（Stopwatch.StartNew / Graphics.FromImage /
     PaintAll 的 sig 字符串拼接）必须 = 0 处   ← 八轮 5 处 → FAIL（如实记录）
  A6 源码：绘制链静态上界（全部 new 都执行的最坏估计）≥ 运行时每 tick 分配的 20%
     → 证明绘制链确实是 gen0 分配的主要来源之一（不是背景噪音）
  A7 目标线：gc0perK ≤ 5（60fps 下 gen0 约 ≥ 3.3 秒一次）—— 九轮实测已过
  A8 源码：绘制热路径里 `Bitmap X = GetDisplay(...)` 的缓存对象不得出现 X.Dispose() = 0 处
  A9 源码：OnPaint catch 若有 AppendAllText 写异常日志，必须带限流（TickCount + ≥1s 间隔）
  A10 运行时：/diag alloc2（DrawPicture 块每帧分配）p50 ≤ 2048B；无数据时 SKIP
  A11 运行时：%TEMP%\\pet_paint_err.txt 体积 ≤ 1MB（异常日志限流生效）
  A12 源码：武器索引 WeaponIdx 函数体内不得有 .Split(（十轮：原每帧 WPN_NAMES[i].Split('|') 分配
     string[]+2 子串 ≈104B/帧，是 alloc2 800B 的候选之一；改成首调拆一次存 wpnIds）
  v1.2 改动：A2 加 ticks≥60000 才判的门槛（刚重启 gen0 样本少，gen1/gen0 会虚高 → 之前 SKIP）；
             A5 只数「无条件每帧」行，`if (x == null) x = Graphics.FromImage(b)` 这类一次性懒初始化放行。

用法：python 每帧分配判据.py [pet.cs 路径] [--nodiag] [--nobench] [--noerrlog]
"""
import math
import os
import re
import sys
import subprocess
import tempfile
import urllib.request

DEFAULT_PET = r"F:\Daodao\src\桌面分身\pet.cs"
DIAG_URL = "http://127.0.0.1:8848/diag"

TH_GC0PERK = 20.0      # 红线（与 重绘判据.py W6 同）
TH_G1_RATIO = 0.15     # gen1/gen0
TH_GC0PERK_GOAL = 5.0  # 目标线
TH_A2_MINTICKS = 60000  # v1.2：A2 样本门槛（约 10 分钟 @100fps；刚重启 gen0 次数少，gen1/gen0 不可信）

BENCH_CS = r'''
using System;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;

class FrameAllocBench {
    static long Per(int n, Action a) {
        a();
        long s = GC.GetAllocatedBytesForCurrentThread();
        for (int i = 0; i < n; i++) a();
        long e = GC.GetAllocatedBytesForCurrentThread();
        return (e - s) / n;
    }
    static long PerSig(int n) {
        int species = 3, petMode = 0, poseIdx = 1;
        bool riding = false, sitting = false, lying = false, moving = false;
        object poses = new object();
        string last = null;
        Func<int, string> f = (i) => (riding ? "R" : "N") + (sitting ? "s" : "-") + (lying ? "y" : "-")
            + ((false && !riding) ? "w" : "-") + species + petMode
            + (moving ? "m" : "p") + ((poses != null) ? poseIdx : 0);
        last = f(0);
        long s = GC.GetAllocatedBytesForCurrentThread();
        for (int i = 0; i < n; i++) last = f(i);
        long e = GC.GetAllocatedBytesForCurrentThread();
        GC.KeepAlive(last);
        return (e - s) / n;
    }
    static void Main() {
        Console.WriteLine("VER=" + Environment.Version);
        bool hasApi = typeof(GC).GetMethod("GetAllocatedBytesForCurrentThread") != null;
        Console.WriteLine("HASALLOC=" + hasApi);
        if (!hasApi) return;
        int N = 2000;
        Bitmap bmp = new Bitmap(800, 600, PixelFormat.Format32bppPArgb);
        Console.WriteLine("SolidBrush=" + Per(N, () => { using (SolidBrush b = new SolidBrush(Color.FromArgb(200, 10, 20, 30))) { } }));
        Console.WriteLine("Pen=" + Per(N, () => { using (Pen p = new Pen(Color.FromArgb(200, 10, 20, 30), 2f)) { } }));
        Console.WriteLine("LinearGradientBrush=" + Per(N, () => { using (LinearGradientBrush b = new LinearGradientBrush(new RectangleF(0, 0, 10, 10), Color.Red, Color.Blue, 90f)) { } }));
        Console.WriteLine("GraphicsPath=" + Per(N, () => { using (GraphicsPath gp = new GraphicsPath()) { gp.AddBezier(0, 0, 1, 1, 2, 2, 3, 3); } }));
        Console.WriteLine("Font=" + Per(N, () => { using (Font f = new Font("Microsoft YaHei", 15f, FontStyle.Bold)) { } }));
        Console.WriteLine("Matrix=" + Per(N, () => { using (Matrix mx = new Matrix()) { } }));
        Console.WriteLine("ColorMatrix=" + Per(N, () => { ColorMatrix cm = new ColorMatrix(new float[][] { new float[]{1,0,0,0,0}, new float[]{0,1,0,0,0}, new float[]{0,0,1,0,0}, new float[]{0,0,0,0.5f,0}, new float[]{0,0,0,0,1} }); GC.KeepAlive(cm); }));
        Console.WriteLine("ImageAttributes=" + Per(N, () => { using (ImageAttributes ia = new ImageAttributes()) { ia.SetColorMatrix(new ColorMatrix()); } }));
        Console.WriteLine("GraphicsFromImage=" + Per(N, () => { using (Graphics g = Graphics.FromImage(bmp)) { } }));
        Console.WriteLine("Stopwatch=" + Per(N, () => { Stopwatch sw = Stopwatch.StartNew(); sw.Stop(); GC.KeepAlive(sw); }));
        Console.WriteLine("FromHtml=" + Per(N, () => { Color c = ColorTranslator.FromHtml("#808080"); GC.KeepAlive(c); }));
        Console.WriteLine("SigExact=" + PerSig(N));
        // 缓存对照：同一个 SolidBrush 改 Color，测 0 分配
        using (SolidBrush cached = new SolidBrush(Color.Red)) {
            long s0 = GC.GetAllocatedBytesForCurrentThread();
            for (int i = 0; i < N; i++) cached.Color = Color.FromArgb(1, 2, 3);
            long s1 = GC.GetAllocatedBytesForCurrentThread();
            Console.WriteLine("CachedColorSet=" + ((s1 - s0) / N));
        }
        // gen0 对照：5 万次新建 vs 5 万次复用
        GC.Collect(); GC.WaitForPendingFinalizers(); GC.Collect();
        int g0 = GC.CollectionCount(0);
        for (int i = 0; i < 50000; i++) { using (SolidBrush b = new SolidBrush(Color.FromArgb(200, 10, 20, 30))) { } }
        int dgNew = GC.CollectionCount(0) - g0;
        SolidBrush cached2 = new SolidBrush(Color.FromArgb(200, 10, 20, 30));
        g0 = GC.CollectionCount(0);
        for (int i = 0; i < 50000; i++) { cached2.Color = Color.FromArgb(200, 10, 20, 30); }
        int dgCache = GC.CollectionCount(0) - g0;
        cached2.Dispose();
        Console.WriteLine("Gen0NewBrush50k=" + dgNew);
        Console.WriteLine("Gen0Cached50k=" + dgCache);
        // gen0 预算：从一次 gen0 到下一次 gen0 之间分配的字节
        GC.Collect(0, GCCollectionMode.Forced, true); GC.WaitForPendingFinalizers();
        long start = GC.GetAllocatedBytesForCurrentThread();
        g0 = GC.CollectionCount(0);
        int k = 0;
        while (GC.CollectionCount(0) == g0) { using (SolidBrush b = new SolidBrush(Color.FromArgb(200, 10, 20, 30))) { } k++; }
        long delta = GC.GetAllocatedBytesForCurrentThread() - start;
        Console.WriteLine("Gen0Budget=" + delta);
        Console.WriteLine("Gen0BudgetIters=" + k);
        bmp.Dispose();
    }
}
'''

# 绘制热路径：入口 + 各 Draw*/Paint* 子函数（静态上界口径：这些函数里的 new 都可能每帧执行）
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

# 包裹层：这四个方法体里没有画分支挡着的分配（A5 只查它们）
WRAPPERS = ["PaintAlphaLayer", "OnPaint", "PaintAll", "PaintScene"]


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


def run_bench():
    d = os.path.join(tempfile.gettempdir(), "daodao_framealloc")
    os.makedirs(d, exist_ok=True)
    cs = os.path.join(d, "bench.cs")
    exe = os.path.join(d, "bench.exe")
    with open(cs, "w", encoding="utf-8") as f:
        f.write(BENCH_CS)
    csc = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"),
                       r"Microsoft.NET\Framework64\v4.0.30319\csc.exe")
    if not os.path.exists(csc):
        return None, "csc 不存在：" + csc
    try:
        if os.path.exists(exe):
            os.remove(exe)
        r = subprocess.run([csc, "/nologo", "/platform:x64", "/optimize+",
                            "/reference:System.Drawing.dll", "/out:" + exe, cs],
                           capture_output=True, timeout=120)
    except Exception as e:
        return None, "编译失败 %s" % e
    if r.returncode != 0 or not os.path.exists(exe):
        msg = (r.stdout + r.stderr).decode("utf-8", "ignore")[:300]
        return None, "编译失败 rc=%s %s" % (r.returncode, msg)
    try:
        p = subprocess.run([exe], capture_output=True, timeout=120)
    except Exception as e:
        return None, "运行失败 %s" % e
    out = p.stdout.decode("utf-8", "ignore")
    dct = {}
    for line in out.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            dct[k.strip()] = v.strip()
    return dct, ""


def parse_diag(s):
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
    p = args[0] if args else DEFAULT_PET
    s = open(p, encoding="utf-8", errors="ignore").read()

    # ---------- 静态：热路径 new 分布 ----------
    blocks = {}
    for name, pat in HOT:
        b, ln = block(s, pat)
        if b:
            blocks[name] = b
    miss = [n for n, _ in HOT if n not in blocks]

    def cnt(pat):
        return sum(len(re.findall(pat, b)) for b in blocks.values())

    c_sb = cnt(r"new\s+SolidBrush\(")
    c_pen = cnt(r"new\s+Pen\(")
    c_lgb = cnt(r"new\s+LinearGradientBrush\(")
    c_gp = cnt(r"new\s+GraphicsPath\(")
    c_font = cnt(r"new\s+Font\(")
    c_mat = cnt(r"new\s+(?:System\.Drawing\.Drawing2D\.)?Matrix\(")
    c_cm = cnt(r"new\s+ColorMatrix\(")
    c_ia = cnt(r"new\s+ImageAttributes\(")
    n_save = cnt(r"\.Save\(\)")
    n_bmp = cnt(r"new\s+Bitmap\(")

    # 包裹层里的“无条件每帧分配点”
    wrap_txt = "".join(blocks.get(n, "") for n in WRAPPERS)
    # v1.2（第1类十轮）：只数「无条件每帧」行。`if (x == null) x = Graphics.FromImage(b)` 是首次懒初始化，
    # 整个进程生命周期只走一次，不算每帧分配；注释行也不算。
    def _uncond(pat, txt):
        return sum(1 for ln in txt.splitlines()
                   if re.search(pat, ln) and "== null" not in ln and not ln.strip().startswith("//"))
    w_sw = _uncond(r"Stopwatch\.StartNew\(", wrap_txt)
    w_fi = _uncond(r"Graphics\.FromImage\(", wrap_txt)
    _wrap_nc = "\n".join(ln for ln in wrap_txt.splitlines() if not ln.strip().startswith("//"))
    w_sig = len(re.findall(r"string\s+sig\s*=.*?;", _wrap_nc, flags=re.S))
    w_fh = len(re.findall(r"ColorTranslator\.FromHtml\(", wrap_txt))
    fixed_points = w_sw + w_fi + w_sig

    # ---------- 微基准 ----------
    bench, berr = run_bench() if "--nobench" not in sys.argv else (None, "跳过")

    def bv(k, default=0.0):
        if not bench:
            return default
        try:
            return float(bench.get(k, default))
        except ValueError:
            return default

    b_sb, b_pen, b_lgb, b_gp = bv("SolidBrush"), bv("Pen"), bv("LinearGradientBrush"), bv("GraphicsPath")
    b_font, b_mat, b_cm, b_ia = bv("Font"), bv("Matrix"), bv("ColorMatrix"), bv("ImageAttributes")
    b_fi, b_sw, b_fh, b_sig = bv("GraphicsFromImage"), bv("Stopwatch"), bv("FromHtml"), bv("SigExact")
    b_budget = bv("Gen0Budget")
    b_g0new, b_g0cache = bv("Gen0NewBrush50k", -1), bv("Gen0Cached50k", -1)
    b_cset = bv("CachedColorSet", -1)

    upper_bytes = (c_sb * b_sb + c_pen * b_pen + c_lgb * b_lgb + c_gp * b_gp
                   + c_font * b_font + c_mat * b_mat + c_cm * b_cm + c_ia * b_ia) if bench else 0.0
    fixed_bytes = (w_sw * b_sw + w_fi * b_fi + w_sig * b_sig) if bench else 0.0
    branch_bytes = (w_fh * b_fh) if bench else 0.0

    # ---------- 第1类九轮：异常路径静态检查（A8/A9） ----------
    cached_dispose = 0
    for _nm, _b in blocks.items():
        for _v in set(re.findall(r"Bitmap\s+(\w+)\s*=\s*GetDisplay\s*\(", _b)):
            cached_dispose += len(re.findall(r"\b" + re.escape(_v) + r"\s*\.Dispose\s*\(", _b))
    _onp = blocks.get("OnPaint", "")
    _has_append = "AppendAllText" in _onp
    _throttled = bool(re.search(r"TickCount", _onp)) and bool(re.search(r">=\s*[1-9]\d{2,}", _onp))
    a9_ok = (not _has_append) or _throttled
    _errpath = os.path.join(os.environ.get("TEMP") or tempfile.gettempdir(), "pet_paint_err.txt")
    try:
        errlog_bytes = os.path.getsize(_errpath) if os.path.exists(_errpath) else 0
    except Exception:
        errlog_bytes = -1

    # ---------- 运行时 ----------
    raw = "" if nodiag else fetch_diag()
    diag = {}
    if raw and not raw.startswith("ERR"):
        diag = parse_diag(raw)
    gc0perK = float(diag.get("gc0perK", 0) or 0) if diag else 0.0
    gc_parts = (diag.get("gc", "0/0/0") or "0/0/0").split("/") if diag else ["0", "0", "0"]
    g0 = int(gc_parts[0]); g1 = int(gc_parts[1]) if len(gc_parts) > 1 else 0
    g1_ratio = (g1 / g0) if g0 else 0.0
    ticks = int(diag.get("ticks", 0) or 0) if diag else 0
    fps = float(diag.get("fps", 0) or 0) if diag else 0.0
    interval_ticks = (1000.0 / gc0perK) if gc0perK > 0 else 0.0
    alloc_per_tick = (gc0perK / 1000.0 * b_budget) if (b_budget and gc0perK) else 0.0
    upper_share = (upper_bytes / alloc_per_tick) if alloc_per_tick else 0.0
    # 第1类九轮：实测分配字段（pet.cs 的 DgAlloc/DgAlloc2 采样）
    alloc_d = diag.get("alloc", {}) if diag else {}
    alloc2_d = diag.get("alloc2", {}) if diag else {}
    alloc_p50 = alloc_d.get("p50") if isinstance(alloc_d, dict) else None
    alloc2_p50 = alloc2_d.get("p50") if isinstance(alloc2_d, dict) else None
    alloc2_n = int(alloc2_d.get("n", 0) or 0) if isinstance(alloc2_d, dict) else 0
    # v1.2（第1类十轮）：/diag allocS 五段 p50：段0 入口→条带前 / 段1 条带循环 / 段2 脸部 / 段3 武器块 / 段4 尾部
    allocS_p50 = None
    _ms = re.search(r"allocS\(([^)]*)\)", raw) if (raw and not raw.startswith("ERR")) else None
    if _ms:
        _segs = []
        for _part in _ms.group(1).split(";"):
            _mm = re.search(r"p50=([0-9.]+)", _part)
            _segs.append(float(_mm.group(1)) if _mm else None)
        if any(v is not None for v in _segs):
            allocS_p50 = _segs

    # ---------- 判据 ----------
    checks = []
    checks.append(("A1 运行时 gc0perK≤%.0f" % TH_GC0PERK, (gc0perK <= TH_GC0PERK) if diag else None))
    a2_ready = bool(diag) and ticks >= TH_A2_MINTICKS
    checks.append(("A2 gen1/gen0≤%.0f%%（ticks≥%d 才判，当前 ticks=%d）"
                   % (TH_G1_RATIO * 100, TH_A2_MINTICKS, ticks), (g1_ratio <= TH_G1_RATIO) if a2_ready else None))
    a3 = None
    if bench and "HASALLOC" in bench:
        a3 = (32 <= b_sb <= 128) and (b_cset == 0)
        a4 = (b_g0new >= 1) and (b_g0cache == 0)
    else:
        a4 = None
    checks.append(("A3 微基准 SolidBrush∈[32,128]B 且缓存改色 0B", a3))
    checks.append(("A4 微基准 5万新建触发gen0≥1 且 5万复用=0", a4))
    checks.append(("A5 热路径无条件每帧分配点=0（Stopwatch/FromImage/sig）", (fixed_points == 0) if bench else None))
    checks.append(("A6 绘制链静态上界 ≥ 每tick分配的20%", (upper_share >= 0.20) if (bench and diag) else None))
    checks.append(("A7 目标线 gc0perK≤%.0f" % TH_GC0PERK_GOAL, (gc0perK <= TH_GC0PERK_GOAL) if diag else None))
    checks.append(("A8 热路径缓存位图不被 Dispose（GetDisplay 返回值，当前 %d 处）" % cached_dispose, cached_dispose == 0))
    checks.append(("A9 OnPaint catch 异常日志限流（TickCount + ≥1s）", a9_ok))
    a10 = None
    if diag and alloc2_p50 is not None:
        a10 = alloc2_p50 <= 2048
    checks.append(("A10 /diag alloc2(DrawPicture块) p50≤2048B（当前 %s）"
                   % (("%.0fB" % alloc2_p50) if alloc2_p50 is not None else "no-data"), a10))
    a11 = None if ("--noerrlog" in sys.argv or nodiag) else (0 <= errlog_bytes <= 1048576)
    checks.append(("A11 %%TEMP%%\\pet_paint_err.txt ≤1MB（当前 %dB）" % errlog_bytes, a11))
    # A12（十轮）：武器索引 WeaponIdx 函数体内不得有 .Split(（原每帧 Split 分配 string[]+子串）
    _wib, _wiln = block(s, r"static int WeaponIdx\(string id\)\s*\{")
    _wsplit = _wib.count(".Split(") if _wib else -1
    a12 = (_wsplit == 0) if _wib else None
    checks.append(("A12 武器索引 WeaponIdx 不每帧 Split（当前 %d 处）" % _wsplit, a12))

    # A13/A14（十一轮）：DrawPicture 在「if (bmp == null) return;」之后是待机主路径（无条件每帧走），
    # 原三处 GraphicsState Save/Restore：st(:11048) / faceSt(:11314) / wst(:11423)，152B×3=456B/帧。
    # A13 要求这段里 .Save()/.Restore( 与 GraphicsState 声明全为 0（早退分支里的 5 处不算）。
    # A14 要求显式逆变换六元齐全：程序既记下正向参数，就必须一一逆回去，缺一个就是变换泄漏（下次画床/图标会歪）。
    _dpb, _dpln = block(s, r"void DrawPicture\(Graphics g, float cx, float cy, float breathe\)")
    _idle = _dpb.split("if (bmp == null) return;", 1)[1] if "if (bmp == null) return;" in _dpb else ""
    # 注释行里的 "g.Save()/GraphicsState" 字样不算（十一轮注释里会写「原 g.Restore(st)」）
    _idle_nc = "\n".join(ln.split("//")[0] for ln in _idle.splitlines())
    _idle_save = len(re.findall(r"\.Save\(\)", _idle_nc)) + len(re.findall(r"\.Restore\(", _idle_nc)) + len(re.findall(r"GraphicsState\s+\w+", _idle_nc))
    a13 = (_idle_save == 0) if _idle else None
    checks.append(("A13 待机主路径 GraphicsState Save/Restore=0（当前 %d 处·原 3 处 456B/帧）" % _idle_save, a13))
    _inv_tokens = ["-stTix", "-stTiy", "-stRot", "-wrot", "-wpx", "-wpy"]
    _inv_hit = sum(1 for _t in _inv_tokens if _t in _idle)
    a14 = (_inv_hit == 6) if _idle else None
    checks.append(("A14 显式逆变换六元齐全（当前 %d/6：%s）" % (_inv_hit, " ".join(_t for _t in _inv_tokens if _t in _idle) or "无"), a14))

    # A15 逆变换数学自检（判据内置，纯 Python）：GDI+ 行向量约定 p' = p·M，默认 MatrixOrder.Prepend 即 M ← X·M（左乘），
    # 所以「按调用反序、每步给逆元」才还原单位阵。模拟 4 种正向组合（常态/侧身/脸反压扁/武器），逆回后量残差。
    def _mm(a, b):
        return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    def _mt(tx, ty):
        return [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [tx, ty, 1.0]]
    def _mr(deg):
        c, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        return [[c, s_, 0.0], [-s_, c, 0.0], [0.0, 0.0, 1.0]]
    def _ms(sx_, sy_):
        return [[sx_, 0.0, 0.0], [0.0, sy_, 0.0], [0.0, 0.0, 1.0]]
    def _inv_resid(seq, undo):
        m = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
        for x in seq: m = _mm(x, m)          # 左乘（Prepend）
        for x in undo: m = _mm(x, m)
        px = 200.0 * m[0][0] + 80.0 * m[1][0] + m[2][0]
        py = 200.0 * m[0][1] + 80.0 * m[1][1] + m[2][1]
        return max(abs(px - 200.0), abs(py - 80.0))
    _res = []
    _res.append(_inv_resid([_mt(93.5, 47.25), _mr(3.7), _ms(0.78, 1.0)], [_ms(1 / 0.78, 1.0), _mr(-3.7), _mt(-93.5, -47.25)]))      # 赶路（含负号翻转另测）
    _res.append(_inv_resid([_mt(12.0, 33.0), _mr(-6.5), _ms(-0.85, 0.92)], [_ms(1 / -0.85, 1 / 0.92), _mr(6.5), _mt(-12.0, -33.0)]))  # 侧身+翻转
    _res.append(_inv_resid([_mt(41.0, -70.0), _ms(1.0, 1.58), _mt(-41.0, 70.0)], [_mt(41.0, -70.0), _ms(1.0, 1 / 1.58), _mt(-41.0, 70.0)]))  # 脸反压扁（轴点 41,-70：T·S·T⁻¹）
    _res.append(_inv_resid([_mt(70.0, -40.0), _mr(18.0)], [_mr(-18.0), _mt(-70.0, 40.0)]))                                          # 武器
    _inv_max = max(_res)
    checks.append(("A15 逆变换数学自检：4 组正向→按判据顺序逆回残差<1e-3px（当前 %.2e px）" % _inv_max, _inv_max < 1e-3))

    print("文件 %s｜热路径函数 %d/%d%s" % (p, len(blocks), len(HOT), ("（缺：" + ",".join(miss) + "）") if miss else ""))
    print("静态上界：SolidBrush=%d Pen=%d LGB=%d GraphicsPath=%d Font=%d Matrix=%d ColorMatrix=%d ImageAttributes=%d Bitmap=%d Save=%d"
          % (c_sb, c_pen, c_lgb, c_gp, c_font, c_mat, c_cm, c_ia, n_bmp, n_save))
    print("包裹层(无条件)：Stopwatch.StartNew=%d Graphics.FromImage=%d sig拼接=%d → %d 处；另分支内 ColorTranslator.FromHtml=%d 处"
          % (w_sw, w_fi, w_sig, fixed_points, w_fh))
    if bench:
        print("微基准：SolidBrush=%.0f Pen=%.0f LGB=%.0f GraphicsPath=%.0f Font=%.0f Matrix=%.0f ColorMatrix=%.0f ImageAttributes=%.0f"
              % (b_sb, b_pen, b_lgb, b_gp, b_font, b_mat, b_cm, b_ia))
        print("        Graphics.FromImage=%.0f Stopwatch=%.0f FromHtml=%.0f sigExact=%.0f 缓存改色=%.0fB"
              % (b_fi, b_sw, b_fh, b_sig, b_cset))
        print("        gen0预算≈%.2fMB（新建 %.0f 个 brush 触发一次）；5万新建 gen0=%d 次、5万复用 gen0=%d 次"
              % (b_budget / 1048576.0, bv("Gen0BudgetIters"), b_g0new, b_g0cache))
        print("模型：静态上界 %.2fKB/帧；无条件固定分配 %.0fB/帧（+分支 FromHtml %.0fB）" % (upper_bytes / 1024.0, fixed_bytes, branch_bytes))
    else:
        print("微基准：%s" % (berr or "失败"))
    if diag:
        print("运行时 /diag：gc0perK=%.2f  gc=%d/%d/%d  gen1/gen0=%.1f%%  ticks=%d  fps=%.1f"
              % (gc0perK, g0, g1, int(gc_parts[2]) if len(gc_parts) > 2 else 0, g1_ratio * 100, ticks, fps))
        print("        gen0 约每 %.1f 帧一次（%.2f s@%.1ffps）；反推分配 %.2f KB/帧；静态上界占比 %.1f%%%s"
              % (interval_ticks, interval_ticks / fps if fps else 0, fps, alloc_per_tick / 1024.0, upper_share * 100,
                 ("；按此占比，清零固定分配预计 gc0perK −%.2f" % (gc0perK * fixed_bytes / alloc_per_tick if alloc_per_tick else 0))))
        if allocS_p50 is not None:
            print("        allocS 分段 p50（0入口→条带前/1条带/2脸/3武器/4尾）：%s 合计=%.0fB"
                  % ("/".join(("%.0f" % v) if v is not None else "na" for v in allocS_p50), sum(v or 0 for v in allocS_p50)))
        print("        实测分配：OnPaint alloc p50=%s；DrawPicture块 alloc2 p50=%s (n=%d)；异常日志=%dB"
              % (("%.0fB" % alloc_p50) if alloc_p50 is not None else "no-data",
                 ("%.0fB" % alloc2_p50) if alloc2_p50 is not None else "no-data", alloc2_n, errlog_bytes))
    else:
        print("运行时：取不到 /diag（%s）" % (raw[:60] or "跳过"))

    ok = sum(1 for _, v in checks if v is True)
    fail = sum(1 for _, v in checks if v is False)
    skip = sum(1 for _, v in checks if v is None)
    for name, v in checks:
        print(("PASS | " if v is True else ("FAIL | " if v is False else "SKIP | ")) + name)
    verdict = "PASS" if fail == 0 and skip == 0 else ("SKIP" if fail == 0 else "FAIL")
    _seg_s = ",".join(("%.0f" % v) if v is not None else "na" for v in allocS_p50) if allocS_p50 else "na"
    print("FRAMEALLOC|checks=%d|pass=%d|fail=%d|skip=%d|%s|gc0perK=%.2f|fixedpts=%d|fixedB=%.0f|upperB=%.0f|share=%.2f|budget=%.0f|cacheDisp=%d|errlogB=%d|alloc2p50=%s|allocS=%s|idleSave=%d|inv=%d/6|invRes=%.2e"
          % (len(checks), ok, fail, skip, verdict, gc0perK, fixed_points, fixed_bytes, upper_bytes, upper_share, b_budget,
             cached_dispose, errlog_bytes, ("%.0f" % alloc2_p50) if alloc2_p50 is not None else "na", _seg_s, _idle_save, _inv_hit, _inv_max))


if __name__ == "__main__":
    main()