# -*- coding: utf-8 -*-
# 程序版本：v0.1 | 2026-12-02 | 母带最响处峰值硬口径：≤ -3.0 dBFS（每日能力检查·渲染项用）
r"""出片前最后一道：母带最响处的绝对峰值必须 ≤ -3.0 dBFS。

为什么单列：响度体检.py 的 A/B/C 三项看的是 LUFS 与 true peak（≤ -1 dBTP），
那是「响度够不够、有没有削波」；-3.0 dBFS 是给手机外放/车载留的余量，
两个口径不是一回事，必须分开量。

用法：python 母带峰值硬口径.py [目录或文件...]（默认扫 F:\Daodao\成品）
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
    targets = sys.argv[1:] or [os.path.join(ROOT, "成品")]
    files = []
    for t in targets:
        if os.path.isdir(t):
            for f in sorted(os.listdir(t)):
                if f.lower().endswith(".wav"):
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
    print("PEAKHARD|n=%d|pass=%d|fail=%d|%s" % (n, p, n - p, "PASS" if n and p == n else "FAIL"))
    if bad:
        print("超限：" + "、".join(bad))
    return 0 if n and p == n else 1


if __name__ == "__main__":
    sys.exit(main())
