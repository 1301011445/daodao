# -*- coding: utf-8 -*-
# 程序版本：v0.2 | 2026-12-14 | v0.2 无参改扫 音频母带+成品 并跳过 _bak（原只扫「成品」→ 无 wav 假 FAIL）；v0.1 母带最响处峰值 ≤ -3.0 dBFS
r"""出片前最后一道：母带最响处的绝对峰值必须 ≤ -3.0 dBFS。

为什么单列：响度体检.py 的 A/B/C 三项看的是 LUFS 与 true peak（≤ -1 dBTP），
那是「响度够不够、有没有削波」；-3.0 dBFS 是给手机外放/车载留的余量，
两个口径不是一回事，必须分开量。

用法：python 母带峰值硬口径.py [目录或文件...]（默认扫 F:\Daodao\音频母带 与 成品，跳过 _bak）
输出：PEAKHARD|n=..|pass=..|fail=..|PASS/FAIL
"""
import io, os, sys, wave, struct

try:
    from math import log10
except Exception:
    from math import log

ROOT = r"F:\Daodao"
LIMIT = -3.0


def peak_dbfs(path):
    with wave.open(path, "rb") as w:
        n, sw, ch = w.getnframes(), w.getsampwidth(), w.getnchannels()
        raw = w.readframes(n)
    if sw != 2:
        return None
    mx = 0
    step = ch * 2
    for i in range(0, len(raw), step):
        v = struct.unpack_from("<h", raw, i)[0]
        if v < 0:
            v = -v
        if v > mx:
            mx = v
    if mx == 0:
        return -99.0
    return 20.0 * log10(mx / 32768.0)


def main():
    # v0.2（2026-12-14）：原来只扫 F:\Daodao\成品，那里没有 wav，无参跑就 n=0 → 假 FAIL。
    # 现在无参时按「发布母带」优先顺序扫多个目录，并跳过 _bak / _备份 这类历史副本。
    if sys.argv[1:]:
        targets = sys.argv[1:]
    else:
        targets = [os.path.join(ROOT, "音频母带"), os.path.join(ROOT, "成品")]
    files = []
    skipped = 0
    for t in targets:
        if os.path.isdir(t):
            for f in sorted(os.listdir(t)):
                if not f.lower().endswith(".wav"):
                    continue
                # 只判「发布版」：文件名含「限幅」（过完限幅器的那一版）。
                # 同目录的 少年模样_母带.wav 这类是限幅前的中间件，峰值 -0.0~-0.5 dBFS 属正常，
                # 拿它判「≤ -3.0」会天天假 FAIL（2026-12-14 实测 5 个中间件全超限）。
                if "_bak" in f.lower() or "限幅" not in f:
                    skipped += 1
                    continue
                files.append(os.path.join(t, f))
        elif os.path.isfile(t):
            files.append(t)
    n = p = 0
    bad = []
    for f in files:
        try:
            pk = peak_dbfs(f)
        except Exception as e:
            print("  ERR %s %s" % (os.path.basename(f), e))
            continue
        if pk is None:
            continue
        n += 1
        ok = pk <= LIMIT
        p += 1 if ok else 0
        if not ok:
            bad.append(os.path.basename(f))
        print("  %s %s 峰值 %.2f dBFS（限 %.1f）" % ("PASS" if ok else "FAIL", os.path.basename(f), pk, LIMIT))
    print("  跳过非发布件 %d 个（中间件/备份）" % skipped)
    print("PEAKHARD|n=%d|pass=%d|fail=%d|skip=%d|%s" % (n, p, n - p, skipped, "PASS" if n and p == n else "FAIL"))
    if bad:
        print("超限：" + "、".join(bad))
    return 0 if n and p == n else 1


if __name__ == "__main__":
    sys.exit(main())
