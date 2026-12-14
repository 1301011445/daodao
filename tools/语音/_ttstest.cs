// 临时测试入口：直接调 pet.cs 里的 TtsWavFast，量"新分句合成"的真实耗时。
// 只合成、不起窗口，所以能量到干净的首包/总耗时。
using System;
using System.Diagnostics;
using System.IO;

class TestProg
{
    static void Main(string[] args)
    {
        DesktopPet.TtsWavFast("嗯", "");                  // 预热，和线上第一次开口同一条路
        string[] cases = new string[] {
            "今天天气不错",
            "我把昨天的数学题又算了一遍，最后一步还是把符号看反了，明天再重做一次",
            "道在，你说吧"
        };
        foreach (string t in cases)
        {
            Stopwatch sw = Stopwatch.StartNew();
            string p = DesktopPet.TtsWavFast(t, "");
            sw.Stop();
            long len = 0;
            try { if (p.Length > 0) len = new FileInfo(p).Length; } catch { }
            Console.WriteLine("CASE|" + t.Length + "|" + (int)sw.Elapsed.TotalMilliseconds + "|" + len + "|" + p);
        }
    }
}
