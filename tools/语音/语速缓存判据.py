# -*- coding: utf-8 -*-
# 程序版本：v0.1 | 2026-12-13 | 新建：短句语速分档与 TTS 缓存键六条判据
"""短句语速分档 + TTS 缓存键判据（第6类十轮）

判据（每条都能脚本判）：
  S1 缓存键并入语速参数        pet.cs 里 wav 文件名哈希串必须含 "|r" + ttsRate
  S2 语速分档存在              t2.Length <= 6 ? 1 : 0（短句 +1 档，长句 0）
  S3 赋值顺序                  sapiWavSp.Rate = ttsRate 必须出现在 SetOutputToWaveFile 之前
  S4 真出声                    GET /tts?t=嗯 返回字节 > 20000
  S5 缓存生效                  同句第二次调用耗时 <= 第一次 * 0.7
  S6 长短比                    2 字短句字节 / 12 字长句字节 <= 0.35

用法：E:\\Python313\\python.exe -X utf8 F:\\Daodao\\tools\\语音\\语速缓存判据.py
末行输出 SRCVOICE|pass=..|fail=..
"""
import io, os, re, sys, time, urllib.request

PET = r"F:\Daodao\src\桌面分身\pet.cs"
BASE = "http://127.0.0.1:8848"

def get(path, timeout=12):
    t0 = time.time()
    req = urllib.request.Request(BASE + path)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        b = r.read()
    return b, time.time() - t0

def main():
    if not os.path.exists(PET):
        print("FAIL | S0 源码不存在 | " + PET); print("SRCVOICE|pass=0|fail=6"); return 1
    s = io.open(PET, encoding="utf-8").read()
    fails = 0

    # S1
    ok = ('"|r" + ttsRate' in s)
    print(("PASS" if ok else "FAIL") + " | S1 缓存键并入语速 | " + ("命中" if ok else "未命中"))
    fails += 0 if ok else 1

    # S2
    ok = re.search(r"int ttsRate = t2\.Length <= 6 \? 1 : 0;", s) is not None
    print(("PASS" if ok else "FAIL") + " | S2 语速分档 ≤6字→1 / 长句→0 | " + ("命中" if ok else "未命中"))
    fails += 0 if ok else 1

    # S3
    i_rate = s.find("sapiWavSp.Rate = ttsRate;")
    i_out = s.find("sapiWavSp.SetOutputToWaveFile(wav);", i_rate if i_rate > 0 else 0)
    ok = i_rate > 0 and i_out > i_rate
    print(("PASS" if ok else "FAIL") + " | S3 Rate 赋值在出文件之前 | rate@%d out@%d" % (i_rate, i_out))
    fails += 0 if ok else 1

    # S4
    try:
        b, dt = get("/tts?t=%E5%97%8F")
        ok = len(b) > 20000
        print(("PASS" if ok else "FAIL") + " | S4 真出声 字节=%d 耗时=%.3fs" % (len(b), dt))
        fails += 0 if ok else 1
    except Exception as e:
        b, dt = b"", -1
        print("FAIL | S4 真出声 | 取不到 " + str(e)[:60]); fails += 1

    # S5 缓存
    try:
        b2, dt2 = get("/tts?t=%E5%97%8F")
        ok = dt > 0 and dt2 <= dt * 0.7 + 0.02
        print(("PASS" if ok else "FAIL") + " | S5 缓存生效 首次=%.3fs 二次=%.3fs" % (dt, dt2))
        fails += 0 if ok else 1
    except Exception as e:
        print("FAIL | S5 缓存生效 | 取不到 " + str(e)[:60]); fails += 1

    # S6 长短比
    try:
        short, _ = get("/tts?t=%E5%97%8F")
        longt = urllib.parse.quote("今天风大，路上慢一点")
        long, _ = get("/tts?t=" + longt)
        ratio = len(short) / len(long) if long else 9
        ok = ratio <= 0.35
        print(("PASS" if ok else "FAIL") + " | S6 长短比 短=%d 长=%d 比=%.3f" % (len(short), len(long), ratio))
        fails += 0 if ok else 1
    except Exception as e:
        print("FAIL | S6 长短比 | 取不到 " + str(e)[:60]); fails += 1

    print("SRCVOICE|pass=%d|fail=%d" % (6 - fails, fails))
    return 0 if fails == 0 else 1

if __name__ == "__main__":
    import urllib.parse
    sys.exit(main())
