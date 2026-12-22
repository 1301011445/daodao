# 程序版本：v1.0 | 2026-12-22 | 第1类十四轮：GDI+ 池化对象的资源归属与生命周期（真机 csc 微基准 + pet.cs 静态对账）判据 P1–P12
# -*- coding: utf-8 -*-
"""池资源归属判据 v1.0 —— 第1类 dotnet/winforms 落地（2026-12-22，十四轮）

本轮要回答的问题（十二轮把 74 SolidBrush + 49 Pen 改成"永不 Dispose 的常驻槽位池"、十三轮把
GraphicsPath/Font/ColorMatrix/ImageAttributes 也改成常驻复用后，落本地之前必须核清的一笔账）：
  1) 这些 System.Drawing 对象（SolidBrush/Pen/GraphicsPath/Font/ColorMatrix/ImageAttributes）
     到底占的是「GDI 句柄」（每进程默认 10,000 配额，耗尽就画不出来）还是「GDI+ 原生堆」？
     —— 官方：GDI+ 平面 API 的 GdipCreateSolidFill 分配的是 GpSolidFill（GDI+ 对象），
        SolidBrush 只是它的托管包装（SolidBrush.cs 源码 / Microsoft Learn SolidBrush 函数页）；
        GDI 对象（HBRUSH/HPEN/HDC/HBITMAP…）才计入每进程 GDI 句柄配额。
     本轮真机实测（见 P2/P3/P4）：123 个 GDI+ 对象 → GetGuiResources(GR_GDIOBJECTS) 增量 0；
        123 个 GDI HBRUSH → 增量 123；HBRUSH 连续泄漏在第 9997 个失败、句柄总量 10000 触顶。
     ⇒ 十二轮文档里「常驻 GDI 句柄 = 槽数」的措辞要更正为「常驻 GDI+ 原生对象 = 槽数」；
       槽位池常驻 123 个不占 GDI 句柄配额，对 GDI 句柄安全；池对象永不 Dispose 的真正代价是
       常驻 GDI+ 堆内存（123 个对象一次性，有界）。
  2) 不复用（每帧 new）的代价是什么？三种写法实测（N=1500 帧 × 123 个/帧）：
     - 池化改色（pool）    ：0 B/帧托管分配、0 次 gen0 GC、GDI 句柄 Δ0、0.036 ms/帧；
     - 新建+Dispose（dispose）：7872 B/帧（=123×64B 托管包装）、5 次 gen0 GC、原生内存峰 +1.7MB；
     - 新建不 Dispose（drop）：同样 7872 B/帧托管分配、5 次 gen0 GC，但原生对象要等终结器：
                              私有内存峰 +20MB（≈ dispose 的 10 倍）、耗时 0.142 ms/帧（最慢）；
     - 新建并保留（keep，真泄漏）：36900 个对象 → 私有内存 +18MB（≈60 KB/帧，无界），Dispose 后回落。
     ⇒ 「常驻池」与「泄漏」的差别在数量有界；「不 Dispose 但会复用」是池化允许的，
       「不 Dispose 也不复用（drop）」靠终结器兜底 → 内存峰值高一个量级、耗时最慢，判据把它钉成对照。
  3) 本地 pet.cs 目前仍是十轮前基线（十二/十三轮补丁只在云端/归档，未落 F 盘）：
     P9/P10 如实 FAIL，记录基线计数，等下一轮本地落补丁后复跑本判据期望转 PASS。

判据（P1–P12）：
  P1  本机 csc 编译 + 运行微基准成功，输出可解析（VER / HASALLOC=True）
  P2  归属：创建 74 SolidBrush + 49 Pen + 8 GraphicsPath 后 GDI 句柄增量 = 0（|Δ| ≤ 4）
  P3  对照有效：创建 123 个 GDI HBRUSH → Δ = 123（±12）；DeleteObject 后回到基线（±16）
  P4  默认每进程 GDI 配额实测：HBRUSH 泄漏到失败 CREATED ∈ [9000, 10000]、FAILAT == CREATED、
      HANDLES_NOW ∈ [9900, 10050]（默认 10,000）；全数释放后 ≤ 64
  P5  池化模式：POOL_ALLOC_PER_FRAME ≤ 8 B、POOL_GC0 == 0、POOL_GDI_DELTA ≤ 4
  P6  新建+Dispose：DISPOSE_ALLOC_PER_FRAME ∈ [123×60, 123×80]（7380–9840）、GC0 ≥ 1、GDI Δ ≤ 4
  P7  新建不 Dispose（drop）：DROP_ALLOC 与 DISPOSE_ALLOC 相差 ≤ 5%、GDI Δ ≤ 4、
      DROP_PRIV_PEAK ≥ 3 × DISPOSE_PRIV_DELTA（原生内存峰值高一个量级）、
      FullCollect 后 DROP_PRIV_AFTER_FINALIZE ≤ 0.5 × PEAK（终结器确实回收）
  P8  真泄漏（keep）：KEEP_GDI_DELTA ≤ 4、KEEP_PRIV_DELTA_PER_FRAME ≥ 20000 B（无界增长）、
      Dispose 后 KEEP_PRIV_AFTER_DISPOSE ≤ 0.3 × KEEP_PRIV_DELTA
  P9  静态·本地 pet.cs：热路径 new SolidBrush = 0、new Pen = 0、using(new SolidBrush/Pen) = 0、
      class DaoBrushPool 存在（十二轮补丁已落本地）—— 本地基线如实 FAIL
  P10 静态·本地 pet.cs：new GraphicsPath = 0、new Font = 0、new ColorMatrix = 0、
      new ImageAttributes = 0、class DaoGeoPool 存在（十三轮已落本地）—— 本地基线如实 FAIL
  P11 平凡解排除：喂「空源」「纯注释伪造源」给静态判定，必须判 FAIL（否则 P11 FAIL）
  P12 信息项（不计分）：三种模式每帧耗时（ms×1000）对照，记录「池化最快 / dispose 次之 / drop 最慢」

权威来源（2026-12-22 检索）：
  - Microsoft Learn《GDI Objects》 https://learn.microsoft.com/windows/win32/sysinfo/gdi-objects
    （每会话理论上限 65,536；默认每进程上限由 GDIProcessHandleQuota 控制）
  - Microsoft Learn《GetGuiResources (winuser.h)》
    https://learn.microsoft.com/windows/win32/api/winuser/nf-winuser-getguiresources
    （GR_GDIOBJECTS=0 取进程 GDI 对象数）
  - Microsoft Learn（Mark Russinovich 归档）《Pushing the Limits of Windows: USER and GDI Objects – Part 2》
    https://learn.microsoft.com/archive/blogs/markrussinovich/pushing-the-limits-of-windows-user-and-gdi-objects-part-2
    （每进程最多 10,000 个 GDI 对象）
  - Microsoft Learn《SolidBrush 函数》（GDI+ 平面 API：GdipCreateSolidFill → GpSolidFill）
    https://learn.microsoft.com/windows/win32/gdiplus/-gdiplus-solidbrush-flat
  - Microsoft Learn《SolidBrush 类》（Dispose 用法）
    https://learn.microsoft.com/dotnet/api/system.drawing.solidbrush
  - MSDN Magazine《Practical Tips For Boosting The Performance Of Windows Forms Apps》
    https://learn.microsoft.com/archive/msdn-magazine/2006/march/practical-tips-for-boosting-the-performance-of-windows-forms-apps
    （Graphics 对象持有原生资源；MSDN 这里把 brushes/pens/fonts 概称 "GDI handles"——本轮实测按
      GDI+ 对象 / GDI 句柄两类区分，措辞以实测为准）

用法：python 池资源归属判据.py [pet.cs 路径] [--nobench]
"""
import os
import re
import subprocess
import sys
import tempfile

DEFAULT_PET = r"F:\Daodao\src\桌面分身\pet.cs"
CSC = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"),
                   r"Microsoft.NET\Framework64\v4.0.30319\csc.exe")
N_FRAMES = 1500
N_KEEP = 300
HOT_FUNCS = ["DrawPicture", "DrawScenery", "DrawActProps", "DrawBody", "DrawFace",
             "DrawSceneLife", "DrawMoodIcon", "PaintBall", "DrawMouthLayer", "DrawStar", "DrawSleepZ"]

BENCH_CS = r'''
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Runtime.InteropServices;

class PoolLifeBench {
    [DllImport("user32.dll")] static extern uint GetGuiResources(IntPtr hProcess, uint uiFlags);
    [DllImport("gdi32.dll")] static extern IntPtr CreateSolidBrush(uint crColor);
    [DllImport("gdi32.dll")] static extern bool DeleteObject(IntPtr hObject);
    [DllImport("kernel32.dll")] static extern IntPtr GetCurrentProcess();

    static uint Gdi() { return GetGuiResources(GetCurrentProcess(), 0); }
    static long Priv() { using (var p = Process.GetCurrentProcess()) { p.Refresh(); return p.PrivateMemorySize64; } }
    static long Alloc() { return GC.GetAllocatedBytesForCurrentThread(); }
    static void FullCollect() { GC.Collect(); GC.WaitForPendingFinalizers(); GC.Collect(); GC.WaitForPendingFinalizers(); }
    static object sink;
    static void PoolFrame(SolidBrush[] sbs, Pen[] pens, Color[] cols, int f) {
        int k = f & 63;
        for (int i = 0; i < 74; i++) sbs[i].Color = cols[(k + i) & 63];
        for (int i = 0; i < 49; i++) { pens[i].Color = cols[(k + i) & 63]; pens[i].Width = 1f + (i % 5) * 0.5f; }
    }

    static void Main(string[] args) {
        int N = args.Length > 0 ? int.Parse(args[0]) : 2000;
        int NK = args.Length > 1 ? int.Parse(args[1]) : 400;
        Console.WriteLine("VER=" + Environment.Version);
        Console.WriteLine("N=" + N);
        Console.WriteLine("NK=" + NK);
        Console.WriteLine("HASALLOC=" + (typeof(GC).GetMethod("GetAllocatedBytesForCurrentThread") != null));

        Color[] cols = new Color[64];
        for (int i = 0; i < 64; i++) cols[i] = Color.FromArgb(180 + (i % 60), (i * 4) % 256, (i * 7) % 256, (i * 11) % 256);

        // ---------- 1. 归属：GDI+ 对象 vs GDI 句柄 ----------
        { using (var b = new SolidBrush(Color.Black)) { sink = b; } using (var p = new Pen(Color.Black)) { sink = p; } using (var gp = new GraphicsPath()) { gp.AddLine(0, 0, 1, 1); sink = gp; } }
        FullCollect();
        uint g0 = Gdi();
        SolidBrush[] sbs = new SolidBrush[74];
        for (int i = 0; i < 74; i++) sbs[i] = new SolidBrush(cols[i & 63]);
        Pen[] pens = new Pen[49];
        for (int i = 0; i < 49; i++) pens[i] = new Pen(cols[i & 63], 1f + (i % 5) * 0.5f);
        GraphicsPath[] gps = new GraphicsPath[8];
        for (int i = 0; i < 8; i++) gps[i] = new GraphicsPath();
        uint g1 = Gdi();
        Console.WriteLine("GDIPLUS_123_GDI_DELTA=" + (int)(g1 - g0));

        IntPtr[] hbr = new IntPtr[123];
        for (int i = 0; i < 123; i++) hbr[i] = CreateSolidBrush(0x000000FF);
        uint g2 = Gdi();
        Console.WriteLine("GDI_123_GDI_DELTA=" + (int)(g2 - g1));
        int okDel = 0;
        for (int i = 0; i < 123; i++) if (DeleteObject(hbr[i])) okDel++;
        uint g3 = Gdi();
        Console.WriteLine("GDI_DELETE_OK=" + okDel);
        Console.WriteLine("GDI_DELETE_DELTA=" + (int)(g3 - g2));

        // ---------- 2. 默认每进程 GDI 配额实测（HBRUSH 泄漏到顶） ----------
        uint g4 = Gdi();
        var keepH = new List<IntPtr>(12000);
        int failAt = -1;
        for (int i = 0; i < 20000; i++) {
            IntPtr h = CreateSolidBrush(0x00000001);
            if (h == IntPtr.Zero) { failAt = i; break; }
            keepH.Add(h);
        }
        uint g5 = Gdi();
        Console.WriteLine("GDI_LEAK_CREATED=" + keepH.Count);
        Console.WriteLine("GDI_LEAK_FAILAT=" + failAt);
        Console.WriteLine("GDI_LEAK_HANDLES_NOW=" + g5);
        Console.WriteLine("GDI_LEAK_DELTA=" + (int)(g5 - g4));
        for (int i = 0; i < keepH.Count; i++) DeleteObject(keepH[i]);
        keepH.Clear();
        Console.WriteLine("GDI_LEAK_FREED_TO=" + Gdi());

        // ---------- 3. pool 模式：123 个常驻对象，N 帧改色 ----------
        for (int f = 0; f < 80; f++) PoolFrame(sbs, pens, cols, f);
        long ppr0 = Priv(); uint pg0 = Gdi();
        FullCollect();
        long pa0 = Alloc();
        int pgc0 = GC.CollectionCount(0), pgc1 = GC.CollectionCount(1), pgc2 = GC.CollectionCount(2);
        var sw = Stopwatch.StartNew();
        for (int f = 0; f < N; f++) PoolFrame(sbs, pens, cols, f);
        sw.Stop();
        long pa1 = Alloc();
        Console.WriteLine("POOL_ALLOC_PER_FRAME=" + ((pa1 - pa0) / N));
        Console.WriteLine("POOL_GC0=" + (GC.CollectionCount(0) - pgc0));
        Console.WriteLine("POOL_GC1=" + (GC.CollectionCount(1) - pgc1));
        Console.WriteLine("POOL_GC2=" + (GC.CollectionCount(2) - pgc2));
        Console.WriteLine("POOL_GDI_DELTA=" + (int)(Gdi() - pg0));
        Console.WriteLine("POOL_PRIV_DELTA=" + (Priv() - ppr0));
        Console.WriteLine("POOL_MS_PER_FRAME_X1000=" + (int)(sw.Elapsed.TotalMilliseconds * 1000.0 / N));

        // ---------- 4. dispose 模式：每帧新建 123 个并 Dispose ----------
        for (int f = 0; f < 20; f++) { for (int i = 0; i < 74; i++) { using (SolidBrush b = new SolidBrush(cols[i & 63])) { sink = b; } } for (int i = 0; i < 49; i++) { using (Pen p = new Pen(cols[i & 63], 2f)) { sink = p; } } }
        long dpr0 = Priv(); uint dg0 = Gdi();
        FullCollect();
        long da0 = Alloc(); int dgc0 = GC.CollectionCount(0);
        sw.Restart();
        for (int f = 0; f < N; f++) {
            int k = f & 63;
            for (int i = 0; i < 74; i++) { using (SolidBrush b = new SolidBrush(cols[(k + i) & 63])) { sink = b; } }
            for (int i = 0; i < 49; i++) { using (Pen p = new Pen(cols[(k + i) & 63], 2f)) { sink = p; } }
        }
        sw.Stop();
        long da1 = Alloc();
        Console.WriteLine("DISPOSE_ALLOC_PER_FRAME=" + ((da1 - da0) / N));
        Console.WriteLine("DISPOSE_GC0=" + (GC.CollectionCount(0) - dgc0));
        Console.WriteLine("DISPOSE_GDI_DELTA=" + (int)(Gdi() - dg0));
        Console.WriteLine("DISPOSE_PRIV_DELTA=" + (Priv() - dpr0));
        Console.WriteLine("DISPOSE_MS_PER_FRAME_X1000=" + (int)(sw.Elapsed.TotalMilliseconds * 1000.0 / N));

        // ---------- 5. drop 模式：每帧新建 123 个，不 Dispose 不保留（交给终结器） ----------
        for (int f = 0; f < 20; f++) { for (int i = 0; i < 74; i++) { sink = new SolidBrush(cols[i & 63]); } for (int i = 0; i < 49; i++) { sink = new Pen(cols[i & 63], 2f); } }
        long rpr0 = Priv(); uint rg0 = Gdi();
        FullCollect();
        long ra0 = Alloc(); int rgc0 = GC.CollectionCount(0);
        sw.Restart();
        for (int f = 0; f < N; f++) {
            int k = f & 63;
            for (int i = 0; i < 74; i++) { sink = new SolidBrush(cols[(k + i) & 63]); }
            for (int i = 0; i < 49; i++) { sink = new Pen(cols[(k + i) & 63], 2f); }
        }
        sw.Stop();
        long ra1 = Alloc();
        long rprPeak = Priv();
        int rgc0e = GC.CollectionCount(0);
        Console.WriteLine("DROP_ALLOC_PER_FRAME=" + ((ra1 - ra0) / N));
        Console.WriteLine("DROP_GC0=" + (rgc0e - rgc0));
        Console.WriteLine("DROP_GDI_DELTA=" + (int)(Gdi() - rg0));
        Console.WriteLine("DROP_PRIV_PEAK_DELTA=" + (rprPeak - rpr0));
        Console.WriteLine("DROP_MS_PER_FRAME_X1000=" + (int)(sw.Elapsed.TotalMilliseconds * 1000.0 / N));
        FullCollect();
        Console.WriteLine("DROP_PRIV_AFTER_FINALIZE_DELTA=" + (Priv() - rpr0));

        // ---------- 6. keep 模式：每帧新建 123 个并保留（真泄漏） ----------
        FullCollect();
        long kpr0 = Priv(); uint kg0 = Gdi(); long ka0 = Alloc();
        var keep = new List<IDisposable>(NK * 123);
        for (int f = 0; f < NK; f++) {
            int k = f & 63;
            for (int i = 0; i < 74; i++) keep.Add(new SolidBrush(cols[(k + i) & 63]));
            for (int i = 0; i < 49; i++) keep.Add(new Pen(cols[(k + i) & 63], 2f));
        }
        long kpr1 = Priv();
        Console.WriteLine("KEEP_OBJS=" + keep.Count);
        Console.WriteLine("KEEP_ALLOC_PER_FRAME=" + ((Alloc() - ka0) / NK));
        Console.WriteLine("KEEP_GDI_DELTA=" + (int)(Gdi() - kg0));
        Console.WriteLine("KEEP_PRIV_DELTA=" + (kpr1 - kpr0));
        Console.WriteLine("KEEP_PRIV_DELTA_PER_FRAME=" + ((kpr1 - kpr0) / NK));
        for (int i = 0; i < keep.Count; i++) keep[i].Dispose();
        keep.Clear();
        FullCollect();
        Console.WriteLine("KEEP_PRIV_AFTER_DISPOSE_DELTA=" + (Priv() - kpr0));

        // ---------- 7. 收尾：把池对象也释放 ----------
        for (int i = 0; i < 74; i++) sbs[i].Dispose();
        for (int i = 0; i < 49; i++) pens[i].Dispose();
        for (int i = 0; i < 8; i++) gps[i].Dispose();
        FullCollect();
        Console.WriteLine("END_GDI=" + Gdi());
    }
}
'''


def run_bench():
    d = os.path.join(tempfile.gettempdir(), "daodao_poollife")
    os.makedirs(d, exist_ok=True)
    cs = os.path.join(d, "bench.cs")
    exe = os.path.join(d, "bench.exe")
    with open(cs, "w", encoding="utf-8") as f:
        f.write(BENCH_CS)
    if not os.path.exists(CSC):
        return None, "csc 不存在：" + CSC
    try:
        if os.path.exists(exe):
            os.remove(exe)
        r = subprocess.run([CSC, "/nologo", "/platform:x64", "/optimize+",
                            "/reference:System.Drawing.dll", "/out:" + exe, cs],
                           capture_output=True, timeout=120)
    except Exception as e:
        return None, "编译失败 %s" % e
    if r.returncode != 0 or not os.path.exists(exe):
        msg = (r.stdout + r.stderr).decode("utf-8", "ignore")[:300]
        return None, "编译失败 rc=%s %s" % (r.returncode, msg)
    try:
        p = subprocess.run([exe, str(N_FRAMES), str(N_KEEP)], capture_output=True, timeout=180)
    except Exception as e:
        return None, "运行失败 %s" % e
    out = p.stdout.decode("utf-8", "ignore")
    dct = {}
    for line in out.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            dct[k.strip()] = v.strip()
    if "VER" not in dct:
        return None, "输出无法解析：" + out[:200]
    return dct, ""


def strip_cs(src):
    """单遍扫描去注释/字符串/字符字面量（保留换行），防注释里写 new SolidBrush( 骗计数，
       也防 "http://..." 里的 // 被当成注释吃掉半份源码"""
    out = []
    i, n = 0, len(src)
    while i < n:
        c = src[i]
        nxt = src[i + 1] if i + 1 < n else ""
        if c == "/" and nxt == "/":
            j = src.find("\n", i)
            i = n if j < 0 else j
        elif c == "/" and nxt == "*":
            j = src.find("*/", i + 2)
            i = n if j < 0 else j + 2
            out.append(" ")
        elif c == "@" and nxt == '"':
            i += 2
            while i < n:
                if src[i] == '"':
                    if i + 1 < n and src[i + 1] == '"':
                        i += 2
                        continue
                    i += 1
                    break
                i += 1
            out.append('""')
        elif c == '"':
            i += 1
            while i < n:
                if src[i] == "\\":
                    i += 2
                    continue
                if src[i] == '"' or src[i] == "\n":
                    i += 1
                    break
                i += 1
            out.append('""')
        elif c == "'":
            i += 1
            while i < n:
                if src[i] == "\\":
                    i += 2
                    continue
                if src[i] == "'" or src[i] == "\n":
                    i += 1
                    break
                i += 1
            out.append("''")
        else:
            out.append(c)
            i += 1
    return "".join(out)


def judge_static(src):
    """对一份 pet.cs 源码做静态计数，返回 (metrics, gates9, gates10)"""
    clean = strip_cs(src)
    m = {}
    m["cleanLen"] = len(clean)
    m["newSB"] = len(re.findall(r"new\s+SolidBrush\s*\(", clean))
    m["newPen"] = len(re.findall(r"new\s+Pen\s*\(", clean))
    m["usingDiscard"] = len(re.findall(r"using\s*\(\s*(?:SolidBrush|Pen)\s+\w+\s*=\s*new\s+", clean))
    m["newGP"] = len(re.findall(r"new\s+GraphicsPath\s*\(", clean))
    m["newFont"] = len(re.findall(r"new\s+Font\s*\(", clean))
    m["newCM"] = len(re.findall(r"new\s+ColorMatrix\s*\(", clean))
    m["newIA"] = len(re.findall(r"new\s+ImageAttributes\s*\(", clean))
    m["hasBrushPool"] = 1 if re.search(r"class\s+DaoBrushPool\b", clean) else 0
    m["hasGeoPool"] = 1 if re.search(r"class\s+DaoGeoPool\b", clean) else 0
    m["hasHotAny"] = 1 if any(re.search(r"\b" + fn + r"\s*\(", clean) for fn in HOT_FUNCS) else 0
    # 真实性闸：去掉注释/字符串后源码仍须像 pet.cs（含热路径方法名 + 足够体积），
    # 否则「空壳类源 / 删光的退化源」会平凡满足「没有 new」→ 平凡解排除
    m["isRealPet"] = 1 if (m["hasHotAny"] == 1 and m["cleanLen"] >= 20000) else 0
    g9 = (m["isRealPet"] == 1 and m["newSB"] == 0 and m["newPen"] == 0 and m["usingDiscard"] == 0 and m["hasBrushPool"] == 1)
    g10 = (m["isRealPet"] == 1 and m["newGP"] == 0 and m["newFont"] == 0 and m["newCM"] == 0 and m["newIA"] == 0 and m["hasGeoPool"] == 1)
    return m, g9, g10


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    nobench = "--nobench" in sys.argv
    pet = args[0] if args else DEFAULT_PET
    gates = []  # (id, title, ok(None=skip), detail)

    # ---------- 静态（先跑，作为 P11 平凡解排除的基础） ----------
    if os.path.exists(pet):
        src = open(pet, "r", encoding="utf-8", errors="ignore").read()
        m, g9, g10 = judge_static(src)
        src_ok = True
    else:
        src = ""
        m, g9, g10 = {"newSB": 0, "newPen": 0, "usingDiscard": 0, "newGP": 0, "newFont": 0,
                      "newCM": 0, "newIA": 0, "hasBrushPool": 0, "hasGeoPool": 0, "hasHotAny": 0}, False, False
        src_ok = False

    # ---------- 动态微基准 ----------
    if nobench:
        b, err = None, "SKIP（--nobench）"
    else:
        b, err = run_bench()

    if b is None:
        gates.append(("P1", "本机 csc 编译 + 运行微基准", None, err))
    else:
        gates.append(("P1", "本机 csc 编译 + 运行微基准", b.get("HASALLOC") == "True",
                      "VER=%s N=%s NK=%s HASALLOC=%s" % (b.get("VER"), b.get("N"), b.get("NK"), b.get("HASALLOC"))))

    def gi(k):
        try:
            return int(float(b.get(k)))
        except Exception:
            return None

    if b is None:
        for gid, title in [("P2", "GDI+ 123 对象 GDI 句柄增量 = 0"), ("P3", "GDI HBRUSH 123 对照增量 = 123 且删除回落"),
                           ("P4", "每进程 GDI 默认配额实测 ≈ 10,000"), ("P5", "池化池模式：0 B/帧 + 0 GC0 + GDI Δ0"),
                           ("P6", "新建+Dispose：≈7872 B/帧"), ("P7", "新建不 Dispose（drop）：峰值高一个量级、终结器回收"),
                           ("P8", "新建并保留（keep 真泄漏）：内存无界增长、Dispose 回落")]:
            gates.append((gid, title, None, err))
    else:
        v = gi("GDIPLUS_123_GDI_DELTA")
        gates.append(("P2", "GDI+ 123 对象（74 SolidBrush+49 Pen+8 GraphicsPath）GDI 句柄增量 = 0（|Δ|≤4）",
                      v is not None and abs(v) <= 4, "Δ=%s" % b.get("GDIPLUS_123_GDI_DELTA")))
        v1, v2 = gi("GDI_123_GDI_DELTA"), gi("GDI_DELETE_DELTA")
        ok3 = (v1 is not None and 110 <= v1 <= 135 and v2 is not None and -130 <= v2 <= -100 and b.get("GDI_DELETE_OK") == "123")
        gates.append(("P3", "对照：创建 123 个 GDI HBRUSH → Δ=123（±12），DeleteObject 后回落（±16）",
                      ok3, "创建Δ=%s 删除Δ=%s okDel=%s" % (b.get("GDI_123_GDI_DELTA"), b.get("GDI_DELETE_DELTA"), b.get("GDI_DELETE_OK"))))
        vc, vf, vh, vfr = gi("GDI_LEAK_CREATED"), gi("GDI_LEAK_FAILAT"), gi("GDI_LEAK_HANDLES_NOW"), gi("GDI_LEAK_FREED_TO")
        ok4 = (vc is not None and 9000 <= vc <= 10000 and vf == vc and vh is not None and 9900 <= vh <= 10050 and vfr is not None and vfr <= 64)
        gates.append(("P4", "每进程 GDI 默认配额实测：泄漏到失败 CREATED∈[9000,10000]、HANDLES_NOW∈[9900,10050]、释放后≤64",
                      ok4, "created=%s failAt=%s handlesNow=%s freedTo=%s" % (vc, vf, vh, vfr)))
        pa, pgc, pgd = gi("POOL_ALLOC_PER_FRAME"), gi("POOL_GC0"), gi("POOL_GDI_DELTA")
        ok5 = (pa is not None and pa <= 8 and pgc == 0 and pgd is not None and abs(pgd) <= 4)
        gates.append(("P5", "池化模式：POOL_ALLOC_PER_FRAME ≤ 8B、GC0=0、GDI Δ≤4",
                      ok5, "alloc/frame=%s gc0=%s gdiΔ=%s privΔ=%s ms×1000=%s" % (b.get("POOL_ALLOC_PER_FRAME"), b.get("POOL_GC0"), b.get("POOL_GDI_DELTA"), b.get("POOL_PRIV_DELTA"), b.get("POOL_MS_PER_FRAME_X1000"))))
        da, dgc, dgd, dpr = gi("DISPOSE_ALLOC_PER_FRAME"), gi("DISPOSE_GC0"), gi("DISPOSE_GDI_DELTA"), gi("DISPOSE_PRIV_DELTA")
        ok6 = (da is not None and 7380 <= da <= 9840 and dgc is not None and dgc >= 1 and dgd is not None and abs(dgd) <= 4)
        gates.append(("P6", "新建+Dispose：ALLOC∈[7380,9840] B/帧、GC0≥1、GDI Δ≤4",
                      ok6, "alloc/frame=%s gc0=%s gdiΔ=%s privΔ=%s ms×1000=%s" % (b.get("DISPOSE_ALLOC_PER_FRAME"), b.get("DISPOSE_GC0"), b.get("DISPOSE_GDI_DELTA"), b.get("DISPOSE_PRIV_DELTA"), b.get("DISPOSE_MS_PER_FRAME_X1000"))))
        ra, rgc, rgd, rpk, rfin = gi("DROP_ALLOC_PER_FRAME"), gi("DROP_GC0"), gi("DROP_GDI_DELTA"), gi("DROP_PRIV_PEAK_DELTA"), gi("DROP_PRIV_AFTER_FINALIZE_DELTA")
        near = (ra is not None and da is not None and abs(ra - da) <= max(1, 0.05 * max(da, 1)))
        ok7 = (near and rgd is not None and abs(rgd) <= 4 and rpk is not None and dpr is not None and rpk >= 3 * max(dpr, 1)
               and rfin is not None and rfin <= 0.5 * rpk)
        gates.append(("P7", "drop（new 不 Dispose）：ALLOC≈dispose、GDI Δ≤4、PRIV峰值≥3×dispose、终结器后回落≤0.5×峰值",
                      ok7, "alloc/frame=%s(dispose %s) gdiΔ=%s peak=%s (dispose %s, ×%.1f) afterFinalize=%s ms×1000=%s" % (
                          b.get("DROP_ALLOC_PER_FRAME"), b.get("DISPOSE_ALLOC_PER_FRAME"), b.get("DROP_GDI_DELTA"), rpk, dpr,
                          (rpk / dpr) if (rpk is not None and dpr) else 0, rfin, b.get("DROP_MS_PER_FRAME_X1000"))))
        kgd, kpf, ktot, kafter = gi("KEEP_GDI_DELTA"), gi("KEEP_PRIV_DELTA_PER_FRAME"), gi("KEEP_PRIV_DELTA"), gi("KEEP_PRIV_AFTER_DISPOSE_DELTA")
        ok8 = (kgd is not None and abs(kgd) <= 4 and kpf is not None and kpf >= 20000 and ktot is not None and kafter is not None and kafter <= 0.3 * ktot)
        gates.append(("P8", "keep 真泄漏：GDI Δ≤4、PRIV/帧≥20000B（无界）、Dispose 后回落≤0.3×峰值",
                      ok8, "objs=%s alloc/frame=%s gdiΔ=%s priv=%s priv/frame=%s afterDispose=%s" % (
                          b.get("KEEP_OBJS"), b.get("KEEP_ALLOC_PER_FRAME"), b.get("KEEP_GDI_DELTA"), b.get("KEEP_PRIV_DELTA"), b.get("KEEP_PRIV_DELTA_PER_FRAME"), b.get("KEEP_PRIV_AFTER_DISPOSE_DELTA"))))

    # ---------- P9 / P10 静态（本地 pet.cs 基线，如实 FAIL） ----------
    if not src_ok:
        gates.append(("P9", "静态·本地 pet.cs 笔刷/画笔池（十二轮补丁已落）", False, "pet.cs 不存在：%s" % pet))
        gates.append(("P10", "静态·本地 pet.cs 几何/字体/矩阵池（十三轮补丁已落）", False, "pet.cs 不存在"))
    else:
        gates.append(("P9", "静态·本地 pet.cs：热路径 new SolidBrush=0 / new Pen=0 / using(弃)=0 / class DaoBrushPool 存在",
                      g9, "newSB=%d newPen=%d usingDiscard=%d hasBrushPool=%d（基线未落补丁→如实 FAIL）" % (m["newSB"], m["newPen"], m["usingDiscard"], m["hasBrushPool"])))
        gates.append(("P10", "静态·本地 pet.cs：new GraphicsPath=0 / new Font=0 / new ColorMatrix=0 / new ImageAttributes=0 / class DaoGeoPool 存在",
                      g10, "newGP=%d newFont=%d newCM=%d newIA=%d hasGeoPool=%d（基线未落补丁→如实 FAIL）" % (m["newGP"], m["newFont"], m["newCM"], m["newIA"], m["hasGeoPool"])))

    # ---------- P11 平凡解排除 ----------
    fakes = {
        "空源": "",
        "纯注释伪造源": "// new SolidBrush(0) new Pen(0) new GraphicsPath(0)\n/* class DaoBrushPool class DaoGeoPool */\n",
        "空壳类源": "class DaoBrushPool { } class DaoGeoPool { }",
    }
    fk_ok, fk_d = [], []
    for nm, s in fakes.items():
        _fm, fg9, fg10 = judge_static(s)
        isfail = (not fg9) and (not fg10)
        fk_ok.append(isfail)
        fk_d.append("%s:%s" % (nm, "FAIL" if isfail else "误PASS"))
    gates.append(("P11", "平凡解排除：空源 / 纯注释伪造源 / 空壳类源 必须判 FAIL", all(fk_ok), "；".join(fk_d)))

    # ---------- P12 信息项（不计分） ----------
    if b is not None:
        print("INFO | P12 每帧耗时（ms×1000，1500 帧平均）：池化 %s ／ 新建+Dispose %s ／ 新建不Dispose(drop) %s ／ keep %s" % (
            b.get("POOL_MS_PER_FRAME_X1000"), b.get("DISPOSE_MS_PER_FRAME_X1000"), b.get("DROP_MS_PER_FRAME_X1000"), b.get("KEEP_ALLOC_PER_FRAME")))

    npass = nfail = nskip = 0
    for gid, title, ok, detail in gates:
        if ok is None:
            print("SKIP | %s %s（%s）" % (gid, title, detail)); nskip += 1
        elif ok:
            print("PASS | %s %s（%s）" % (gid, title, detail)); npass += 1
        else:
            print("FAIL | %s %s（%s）" % (gid, title, detail)); nfail += 1
    verdict = "FAIL" if nfail else ("SKIP" if nskip else "PASS")
    print("文件 %s" % pet)
    print("POOLLIFE|checks=%d|pass=%d|fail=%d|skip=%d|%s|newSB=%d|newPen=%d|usingDiscard=%d|newGP=%d|newFont=%d|newCM=%d|newIA=%d|hasBrushPool=%d|hasGeoPool=%d|gdipD=%s|gdiCtrl=%s|gdiTop=%s|poolAlloc=%s|dispAlloc=%s|dropAlloc=%s|dropPeak/disp=%s|keepPerFrame=%s" % (
        len(gates), npass, nfail, nskip, verdict, m["newSB"], m["newPen"], m["usingDiscard"], m["newGP"], m["newFont"], m["newCM"], m["newIA"],
        m["hasBrushPool"], m["hasGeoPool"],
        b.get("GDIPLUS_123_GDI_DELTA") if b else "-", b.get("GDI_123_GDI_DELTA") if b else "-", b.get("GDI_LEAK_CREATED") if b else "-",
        b.get("POOL_ALLOC_PER_FRAME") if b else "-", b.get("DISPOSE_ALLOC_PER_FRAME") if b else "-", b.get("DROP_ALLOC_PER_FRAME") if b else "-",
        ("%.1f" % (float(b["DROP_PRIV_PEAK_DELTA"]) / float(b["DISPOSE_PRIV_DELTA"]))) if (b and b.get("DISPOSE_PRIV_DELTA") not in (None, "0")) else "-",
        b.get("KEEP_PRIV_DELTA_PER_FRAME") if b else "-"))
    sys.exit(1 if nfail else 0)


if __name__ == "__main__":
    main()