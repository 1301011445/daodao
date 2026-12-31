# -*- coding: utf-8 -*-
# 程序版本：v0.2 | 2026-12-31 | Q-340 V4 缓存判据去 flaky：每轮语料带唯一 3 位后缀，首问冷合成不命中旧缓存
"""语音体检：对运行中的「道」真发三次 /tts，量首字节延迟、总耗时、音频时长，算 RTF。

判据（阈值来自 Picovoice TTS benchmark 与 piper 文档口径）：
  V1 首字节延迟 FTTS：预热后（第 2、3 句）最大 <= 150 ms
  V1b 冷启首句 <= 800 ms（引擎初始化只收一次，但不能拖到秒级）
  V2 实时率 RTF <= 0.10（预热后最差，冷启单列）
  V3 音色 >= 2 档，且含「少年声(清亮偏高)」与「自然声(日常感)」两档映射
  V4 同句二次请求 <= 首次总耗时的 0.7 倍（有缓存复用，否则每次都在重算）
     2026-12-31 Q-340：每轮给 3 句加 3 位唯一后缀（总长 5/16/32 字，仍分别落在 ≤6/≤26/>26 语速档），
     保证首问是该句首次合成（磁盘缓存不命中），二次请求才命中；旧版固定句子会被上一轮缓存污染偶发 FAIL。
  V5 TTS 失败可观测：崩溃日志或 pet.cs 里有 ttsd 记录（错误不静默）

用法：python "F:\\Daodao\\tools\\语音\\语音体检.py"
输出末行：VSPEECH|n=|pass=|fail=|PASS/FAIL
"""
import http.client
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.parse

HOST = "127.0.0.1"
PORT = 8848
FFMPEG = r"F:\Daodao\tools\_py_libs\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v9.0.2.exe"
PET = r"F:\Daodao\src\桌面分身\pet.cs"
VOICES = r"F:\Daodao\src\桌面分身\_bundle\voices.txt"
CLOG = r"F:\Daodao\崩溃日志.txt"

# Q-340：每轮唯一 3 位 base36 后缀，避免 TtsWavBytes 的磁盘缓存 sw<hash>.wav 被上一轮预热。
_CH = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
_N = int(time.time() * 1000) % (36 ** 3)
TAG = _CH[(_N // 36 // 36) % 36] + _CH[(_N // 36) % 36] + _CH[_N % 36]
TEXTS = ["早。" + TAG, "今天天气不错，出去走走。" + TAG, "你昨天说的那件事我记下了，等你有空再细讲，别急。" + TAG]


def probe(text, cold=True):
    """返回 (首字节秒, 总秒, 字节数, 内容)"""
    q = "/tts?t=" + urllib.parse.quote(text)
    t0 = time.perf_counter()
    c = http.client.HTTPConnection(HOST, PORT, timeout=30)
    c.request("GET", q)
    r = c.getresponse()
    first = None
    buf = []
    while True:
        chunk = r.read(4096)
        if first is None and chunk:
            first = time.perf_counter() - t0
        if not chunk:
            break
        buf.append(chunk)
    total = time.perf_counter() - t0
    c.close()
    body = b"".join(buf)
    return (first or total), total, len(body), body


def duration_of(body):
    fd, p = tempfile.mkstemp(suffix=".mp3")
    os.close(fd)
    with open(p, "wb") as f:
        f.write(body)
    try:
        out = subprocess.run([FFMPEG, "-i", p], capture_output=True, text=True, encoding="utf-8", errors="ignore")
        m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", out.stderr)
        if not m:
            return None
        return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    finally:
        try:
            os.remove(p)
        except OSError:
            pass


def voices_check():
    names = []
    if os.path.exists(VOICES):
        names = [l.strip() for l in open(VOICES, encoding="utf-8") if l.strip()]
    # 音色轮换表：用户口径「少年声(清亮偏高)=Yunxia」「自然声(日常)=Xiaoxiao」
    teen = [n for n in names if "Yunxia" in n or "Yunye" in n]
    natural = [n for n in names if "Xiaoxiao" in n]
    return len(set(names)), len(teen) > 0, len(natural) > 0


def main():
    res = []
    ftts, totals, durs = [], [], []
    for t in TEXTS:
        try:
            f, tot, n, body = probe(t)
        except Exception as e:
            res.append(("V1 首字节延迟", False, "请求失败：%s" % e))
            print("FAIL V1 首字节延迟 | %s" % e)
            break
        ftts.append(f)
        totals.append(tot)
        d = duration_of(body)
        if d:
            durs.append((d, tot))
        print("  采样 %-36s 首字节 %.0f ms 总 %.2f s %d B 音频 %.2f s" % (t[:36], f * 1000, tot, n, d or 0))

    if ftts:
        warm = ftts[1:] if len(ftts) > 1 else ftts
        mx = max(warm) * 1000
        cold = ftts[0] * 1000
        res.append(("V1 首字节延迟", mx <= 150, "预热后最大 %.0f ms（阈值 <=150）" % mx))
        print(("PASS" if mx <= 150 else "FAIL") + " V1 首字节延迟（预热后） | 最大 %.0f ms" % mx)
        res.append(("V1b 冷启首句", cold <= 800, "首句 %.0f ms（阈值 <=800）" % cold))
        print(("PASS" if cold <= 800 else "FAIL") + " V1b 冷启首句 | %.0f ms" % cold)
    if durs:
        warmd = durs[1:] if len(durs) > 1 else durs
        worst = max(tot / d for d, tot in warmd)
        res.append(("V2 实时率", worst <= 0.10, "预热后最差 RTF %.3f（阈值 <=0.10）" % worst))
        print(("PASS" if worst <= 0.10 else "FAIL") + " V2 实时率（预热后） | 最差 RTF %.3f" % worst)

    nv, teen, nat = voices_check()
    ok3 = nv >= 2 and teen and nat
    res.append(("V3 音色档", ok3, "音色 %d 档，少年声 %s，自然声 %s" % (nv, teen, nat)))
    print(("PASS" if ok3 else "FAIL") + " V3 音色档 | %d 档 / 少年声 %s / 自然声 %s" % (nv, teen, nat))

    if totals:
        try:
            f2, tot2, n2, body2 = probe(TEXTS[1])
            ratio = tot2 / totals[1] if totals[1] else 9
            ok4 = ratio <= 0.7
            res.append(("V4 缓存复用", ok4, "二次/首次耗时比 %.2f（阈值 <=0.70）" % ratio))
            print(("PASS" if ok4 else "FAIL") + " V4 缓存复用 | 二次/首次耗时比 %.2f" % ratio)
        except Exception as e:
            res.append(("V4 缓存复用", False, "二次请求失败：%s" % e))
            print("FAIL V4 缓存复用 | %s" % e)

    log = ""
    if os.path.exists(CLOG):
        log = open(CLOG, encoding="utf-8", errors="ignore").read()
    src = open(PET, encoding="utf-8", errors="ignore").read() if os.path.exists(PET) else ""
    ok5 = ("ttsd" in log) or ("ttsd" in src)
    res.append(("V5 失败可观测", ok5, "崩溃日志/源码里有 ttsd 记录：%s" % ok5))
    print(("PASS" if ok5 else "FAIL") + " V5 失败可观测 | ttsd 记录 %s（崩溃日志 %d 行）" % (ok5, len([l for l in log.splitlines() if l.strip()])))

    p = sum(1 for _, ok, _ in res if ok)
    f = len(res) - p
    out = {"时间": time.strftime("%Y-%m-%d %H:%M:%S"), "判据": [{"项": a, "通过": b, "明细": c} for a, b, c in res]}
    with open(r"F:\Daodao\tools\语音\语音体检.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("VSPEECH|n=%d|pass=%d|fail=%d|%s" % (len(res), p, f, "PASS" if f == 0 else "FAIL"))


if __name__ == "__main__":
    main()
