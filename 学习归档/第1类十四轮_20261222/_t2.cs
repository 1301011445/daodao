using System;
using System.Drawing;
class T2 {
  static long Alloc() { return GC.GetAllocatedBytesForCurrentThread(); }
  static void PoolFrame(SolidBrush[] sbs, Pen[] pens, Color[] cols, int f) {
    int k = f & 63;
    for (int i = 0; i < 74; i++) sbs[i].Color = cols[(k + i) & 63];
    for (int i = 0; i < 49; i++) { pens[i].Color = cols[(k + i) & 63]; pens[i].Width = 1f + (i % 5) * 0.5f; }
  }
  static void Main() {
    Color[] cols = new Color[64];
    for (int i = 0; i < 64; i++) cols[i] = Color.FromArgb(200, (i*4)%256, (i*7)%256, (i*11)%256);
    SolidBrush[] sbs = new SolidBrush[74]; for (int i = 0; i < 74; i++) sbs[i] = new SolidBrush(cols[i & 63]);
    Pen[] pens = new Pen[49]; for (int i = 0; i < 49; i++) pens[i] = new Pen(cols[i & 63], 2f);
    for (int f = 0; f < 80; f++) PoolFrame(sbs, pens, cols, f);
    GC.Collect(); GC.WaitForPendingFinalizers(); GC.Collect();
    int N = 1500;
    long a0 = Alloc(); for (int f = 0; f < N; f++) PoolFrame(sbs, pens, cols, f); long a1 = Alloc();
    Console.WriteLine("T2_PER_FRAME=" + ((a1 - a0) / N) + " total=" + (a1 - a0));
    a0 = Alloc(); for (int f = 0; f < N; f++) PoolFrame(sbs, pens, cols, f); a1 = Alloc();
    Console.WriteLine("T2_PER_FRAME_2ND=" + ((a1 - a0) / N) + " total=" + (a1 - a0));
  }
}
