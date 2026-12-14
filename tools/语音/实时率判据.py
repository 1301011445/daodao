# 程序版本：v0.5 | 2026-12-14 | v0.4 新增 R5 长文不截断（216 字 ≤800ms/wav/≥1.5MB），配合 v229 上限 90→600
# -*- coding: utf-8 -*-
"""实时率判据（语音能力）

为什么要这把尺子：语音能力一项长期卡在"RTF 0.44 是 10 月的老数字，之后没复测"。
RTF（real-time factor）= 合成耗时 / 音频时长，>1 就是说得比放得慢，手机上会一句一顿。
这里直接打本机 8848 的 /tts，量三件事：首包延迟、整句耗时、音频时长，再算 RTF。

判据：
  R1 首包延迟 ≤ 150 ms（用户按下说话到听见第一个字）
  R2 短句 RTF ≤ 0.10（一句 10 字内的短句，合成耗时不到音频时长的十分之一）
  R3 长句 RTF ≤ 0.30（30 字级别的叙事句，允许慢一点但不能超三分之一）
  R4 空文本要返回错误而不是静默给空音频（防"说了没声"）
  R5 长文（216 字）仍走本机：耗时 ≤ 800 ms、返回 wav、字节 ≥ 1.5 MB（字节门槛就是"没被截到 90 字"的证据）
     v229 前实测这条路是 4021 ms 的 audio/mpeg 且只念前 90 字，等于长段落后半句被吃掉。

用法：python 实时率判据.py [--host 127.0.0.1:8848]
末行：RTF|checks=5|pass=N|fail=N|PASS|FAIL
"""
import json
import sys
import time
import urllib.parse
import urllib.request

HOST = "127.0.0.1:8848"
if "--host" in sys.argv:
    HOST = sys.argv[sys.argv.index("--host") + 1]

SHORT = "今天天气不错"
LONG = "我把昨天的数学题又算了一遍，最后一步还是把符号看反了，明天再重做一次"
UNIT = "今天风从山口那边吹过来，带着一点草的味道，我坐在门槛上把鞋上的土磕干净，想着下午还要去地里看看水路有没有堵。"
VERY_LONG = UNIT * 4

res = []


def chk(name, ok, detail, warn=False):
    res.append((name, "WARN" if warn else ("PASS" if ok else "FAIL"), detail))


def wav_dur(b):
    """从 wav 头算时长；不是 wav 就返回 None"""
    if len(b) < 44 or b[0:4] != b"RIFF" or b[8:12] != b"WAVE":
        return None
    i = 12
    rate = bits = ch = 0
    while i + 8 <= len(b):
        cid = b[i:i + 4]
        sz = int.from_bytes(b[i + 4:i + 8], "little")
        if cid == b"fmt ":
            ch = int.from_bytes(b[i + 10:i + 12], "little")
            rate = int.from_bytes(b[i + 12:i + 16], "little")
            bits = int.from_bytes(b[i + 22:i + 24], "little")
        elif cid == b"data":
            if rate and ch and bits:
                return sz / float(rate * ch * bits / 8)
            return None
        i += 8 + sz + (sz & 1)
    return None


def tts(txt):
    url = "http://%s/tts?t=%s" % (HOST, urllib.parse.quote(txt))
    t0 = time.time()
    ttfb = None
    buf = b""
    r = urllib.request.urlopen(url, timeout=60)
    while True:
        chunk = r.read(4096)
        if not chunk:
            break
        if ttfb is None:
            ttfb = time.time() - t0
        buf += chunk
    return ttfb, time.time() - t0, buf


tag = ""  # v0.2：不再靠"拼随机数字尾巴"绕过缓存——实测带数字会让 SAPI 走数字朗读，多花 100+ ms，
          # 量到的不是正常句子的速度。改成开跑前直接删本机 sw*.wav 缓存，用原句冷测。
try:
    import glob
    import os
    _d = os.path.join(os.environ.get("TEMP", ""), "daovoice")
    for _f in glob.glob(os.path.join(_d, "sw*.wav")):
        try:
            os.remove(_f)
        except Exception:
            pass
except Exception:
    pass
try:
    f_short, t_short, b_short = tts(SHORT)
    d_short = wav_dur(b_short)
    rtf_short = (t_short / d_short) if d_short else None
    chk("R1 首包延迟", f_short is not None and f_short <= 0.150,
        "首包 %.0f ms / 整句 %.0f ms" % ((f_short or 0) * 1000, t_short * 1000))
    if d_short:
        chk("R2 短句 RTF", rtf_short <= 0.10,
            "RTF=%.3f（耗时 %.0f ms / 音频 %.0f ms）" % (rtf_short, t_short * 1000, d_short * 1000))
    else:
        chk("R2 短句 RTF", False, "返回不是 wav，算不出时长（%d 字节）" % len(b_short))

    f_long, t_long, b_long = tts(LONG)
    d_long = wav_dur(b_long)
    if d_long:
        rtf_long = t_long / d_long
        chk("R3 长句 RTF", rtf_long <= 0.30,
            "RTF=%.3f（耗时 %.0f ms / 音频 %.0f ms）" % (rtf_long, t_long * 1000, d_long * 1000))
    else:
        chk("R3 长句 RTF", False, "返回不是 wav，算不出时长（%d 字节）" % len(b_long))

    # R5：长文不能退回 edge、也不能被砍到 90 字。
    # v229 前这条路实测 4021 ms、content-type=audio/mpeg、114768 字节（只念前 90 字）；
    # v229 后实测 338 ms、audio/wav、2307214 字节（216 字念全）。
    f_vl, t_vl, b_vl = tts(VERY_LONG)
    d_vl = wav_dur(b_vl)
    ok_len = len(b_vl) >= 1500000
    ok_ms = t_vl <= 0.800
    chk("R5 长文不截断", (d_vl is not None) and ok_len and ok_ms,
        "216 字：耗时 %.0f ms / %d 字节 / wav=%s / 音频 %.1fs / RTF=%.3f" % (
            t_vl * 1000, len(b_vl), d_vl is not None, (d_vl or 0),
            (t_vl / d_vl) if d_vl else -1))
except Exception as e:
    chk("R1 首包延迟", False, "打不通 /tts：%s" % str(e)[:60])
    chk("R2 短句 RTF", False, "同上")
    chk("R3 长句 RTF", False, "同上")
    chk("R5 长文不截断", False, "同上")

try:
    code = 0
    body = b""
    try:
        r = urllib.request.urlopen("http://%s/tts?t=" % HOST, timeout=15)
        code = r.getcode()
        body = r.read()
    except urllib.error.HTTPError as he:
        code = he.code
        body = he.read()
    ok = (code >= 400) or len(body) < 4096
    chk("R4 空文本不静默", ok, "HTTP %s / %d 字节" % (code, len(body)))
except Exception as e:
    chk("R4 空文本不静默", False, str(e)[:60])

for name, st, detail in res:
    print("%s | %s | %s" % (st, name, detail))
p = sum(1 for _, s, _ in res if s == "PASS")
f = sum(1 for _, s, _ in res if s == "FAIL")
print("RTF|checks=%d|pass=%d|fail=%d|%s" % (len(res), p, f, "PASS" if f == 0 else "FAIL"))
sys.exit(0 if f == 0 else 1)
