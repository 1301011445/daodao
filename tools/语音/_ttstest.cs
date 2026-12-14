// 临时测试入口：直接调 pet.cs 里的 TtsWavFast，量"整句本机合成"的真实耗时。
// 只合成、不起窗口，所以能量到干净的首包/总耗时。
// v2：跑之前先清 sw*/seg* 缓存，避免"缓存命中 0ms"把结果美化掉。
using System;
using System.Diagnostics;
using System.IO;

class TestProg
{
    static double Dur(string p)
    {
        try
        {
            byte[] b = File.ReadAllBytes(p);
            if (b.Length < 44) return 0;
            int i = 12; int rate = 0, ch = 0, bits = 0;
            while (i + 8 <= b.Length)
            {
                string cid = System.Text.Encoding.ASCII.GetString(b, i, 4);
                int sz = BitConverter.ToInt32(b, i + 4);
                if (cid == "fmt ") { ch = BitConverter.ToInt16(b, i + 10); rate = BitConverter.ToInt32(b, i + 12); bits = BitConverter.ToInt16(b, i + 22); }
                else if (cid == "data")
                {
                    if (rate == 0 || ch == 0 || bits == 0) return 0;
                    return sz / (double)(rate * ch * (bits / 8));
                }
                i += 8 + sz + (sz & 1);
            }
        }
        catch { }
        return 0;
    }

    static void Main(string[] args)
    {
        string dir = Path.Combine(Path.GetTempPath(), "daovoice");
        if (Directory.Exists(dir))
        {
            foreach (string f in Directory.GetFiles(dir, "sw*.wav")) { try { File.Delete(f); } catch { } }
            foreach (string f in Directory.GetFiles(dir, "seg*.wav")) { try { File.Delete(f); } catch { } }
        }
        DesktopPet.TtsWavFast("嗯", "");                  // 预热，和线上第一次开口同一条路
        string[] cases = new string[] {
            "今天天气不错",
            "今天天气不错，2345",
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
            double d = p.Length > 0 ? Dur(p) : 0;
            Console.WriteLine("CASE|" + t.Length + "|" + (int)sw.Elapsed.TotalMilliseconds + "|" + len + "|" + d.ToString("0.00") + "|rtf=" + (d > 0 ? (sw.Elapsed.TotalSeconds / d).ToString("0.000") : "-") + "|" + p);
        }
        Console.WriteLine("DONE");
    }
}
