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
        // 预热：先把 GDI+ DLL 懒加载/字体缓存等一次性开销走掉，再取基线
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
        for (int f = 0; f < 80; f++) PoolFrame(sbs, pens, cols, f);   // 预热 JIT（同一方法体），排除冷启动一次噪声
        long ppr0 = Priv(); uint pg0 = Gdi();          // 先取进程/句柄基线（Priv 首次调用会一次性初始化，不计入分配）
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