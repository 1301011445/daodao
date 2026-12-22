using System;
using System.Drawing;
using System.Drawing.Drawing2D;
class T {
  static long Alloc() { return GC.GetAllocatedBytesForCurrentThread(); }
  static void Main() {
    Color[] cols = new Color[64];
    for (int i = 0; i < 64; i++) cols[i] = Color.FromArgb(200, (i*4)%256, (i*7)%256, (i*11)%256);
    SolidBrush[] sbs = new SolidBrush[74]; for (int i = 0; i < 74; i++) sbs[i] = new SolidBrush(cols[i & 63]);
    Pen[] pens = new Pen[49]; for (int i = 0; i < 49; i++) pens[i] = new Pen(cols[i & 63], 2f);
    int N = 1500;
    // warm
    for (int f = 0; f < 100; f++) { for (int i = 0; i < 74; i++) sbs[i].Color = cols[(f+i)&63]; for (int i = 0; i < 49; i++) pens[i].Color = cols[(f+i)&63]; }
    long a0 = Alloc(); for (int f = 0; f < N; f++) { int k = f & 63; for (int i = 0; i < 74; i++) sbs[i].Color = cols[(k + i) & 63]; } long a1 = Alloc();
    Console.WriteLine("ONLY_SB_COLOR=" + ((a1 - a0) / N));
    a0 = Alloc(); for (int f = 0; f < N; f++) { int k = f & 63; for (int i = 0; i < 49; i++) pens[i].Color = cols[(k + i) & 63]; } a1 = Alloc();
    Console.WriteLine("ONLY_PEN_COLOR=" + ((a1 - a0) / N));
    a0 = Alloc(); for (int f = 0; f < N; f++) { for (int i = 0; i < 49; i++) pens[i].Width = 1f + (i % 5) * 0.5f; } a1 = Alloc();
    Console.WriteLine("ONLY_PEN_WIDTH=" + ((a1 - a0) / N));
    a0 = Alloc(); for (int f = 0; f < N; f++) { int k = f & 63; for (int i = 0; i < 74; i++) sbs[i].Color = cols[(k + i) & 63]; for (int i = 0; i < 49; i++) { pens[i].Color = cols[(k + i) & 63]; pens[i].Width = 1f + (i % 5) * 0.5f; } } a1 = Alloc();
    Console.WriteLine("BOTH=" + ((a1 - a0) / N));
  }
}
