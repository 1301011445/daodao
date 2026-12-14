# -*- coding: utf-8 -*-
"""v230 三档语速实测：同一段文字 40 字(中档 Rate=0) vs 200 字(长档 Rate=-1)，比每秒字数"""
import urllib.parse, urllib.request, io, wave, time

BASE = "http://127.0.0.1:8848/tts?t="
SEG = "今天风从北边来，你把外套扣好，别嫌我啰嗦。走累了就坐一会儿，我不催你。"


def probe(text, label):
    url = BASE + urllib.parse.quote(text)
    t0 = time.time()
    with urllib.request.urlopen(url, timeout=40) as r:
        ct = r.headers.get("Content-Type", "")
        data = r.read()
    ms = round((time.time() - t0) * 1000)
    dur = -1
    try:
        w = wave.open(io.BytesIO(data))
        dur = w.getnframes() / w.getframerate()
    except Exception:
        pass
    cps = len(text) / dur if dur > 0 else 0
    print("TTS|%s|chars=%d|calls=%dms|bytes=%d|dur=%.2fs|cps=%.2f|ct=%s"
          % (label, len(text), ms, len(data), dur, cps, ct))
    return len(text), dur, cps


a = "今天风从北边来，你把外套扣好。"          # 17 字 → 中档 Rate=0
b = SEG * 5                                  # 175 字 → 长档 Rate=-1
print("中档样本字数", len(a), "长档样本字数", len(b))
ca, da, cpa = probe(a, "mid")
cb, db, cpb = probe(b, "long")
if da > 0 and db > 0:
    drop = (cpa - cpb) / cpa * 100
    print("RATE|mid_cps=%.2f|long_cps=%.2f|drop=%.1f%%|%s"
          % (cpa, cpb, drop, "PASS" if 5 <= drop <= 25 else "FAIL"))
    print("基线对照：同 175 字 SAPI 裸测 Rate=0 为 49.23s（本次长档 %.2fs，%.1f%%）"
          % (db, (db / 49.23 - 1) * 100))
