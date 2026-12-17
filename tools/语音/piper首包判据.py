# 程序版本：v1.0 | 2026-12-17 | 第6类十三轮：piper-tts 首包延迟/RTF/内存 判据（P1-P6）
# -*- coding: utf-8 -*-
"""piper-tts 首包与内存判据（第6类十三轮）
用法: python -X utf8 piper首包判据.py [--model PATH] [--json OUT]
末行: PIPER|n=6|pass=X|fail=Y|PASS|FAIL
"""
import sys, os, time, json, argparse, io

MODEL = r"F:\Daodao\models\piper\zh_CN-huayan-medium.onnx"
OUT = r"F:\Daodao\tools\语音\piper首包判据.json"
SENT = "同学们好，我是道，今天我们来一起看这道数学题。"
TH = {"load_ms": 3000, "first_chunk_ms": 1800, "rtf": 0.30, "rss_mb": 350, "peak": 500, "main_switch_ms": 150}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--json", default=OUT)
    ap.add_argument("--text", default=SENT)
    a = ap.parse_args()
    res = {"model": a.model, "text": a.text, "ts": time.strftime("%Y-%m-%d %H:%M:%S")}
    try:
        import psutil
        from piper import PiperVoice, SynthesisConfig
        proc = psutil.Process()
        rss0 = proc.memory_info().rss / 1048576.0
        t0 = time.perf_counter()
        voice = PiperVoice.load(a.model)
        load_ms = (time.perf_counter() - t0) * 1000.0
        rss1 = proc.memory_info().rss / 1048576.0
        cfg = SynthesisConfig()
        t1 = time.perf_counter()
        first = None
        nbytes = 0
        sr = None
        chunks = 0
        for ch in voice.synthesize(a.text, syn_config=cfg):
            if first is None:
                first = (time.perf_counter() - t1) * 1000.0
            b = bytes(ch.audio_int16_bytes) if hasattr(ch, "audio_int16_bytes") else bytes(ch.audio_int16_array.tobytes())
            nbytes += len(b)
            sr = getattr(ch, "sample_rate", sr)
            chunks += 1
        total_ms = (time.perf_counter() - t1) * 1000.0
        sr = sr or 22050
        dur = nbytes / 2.0 / sr
        rtf = (total_ms / 1000.0) / dur if dur > 0 else 99
        import numpy as np
        pcm = np.frombuffer(b"", dtype=np.int16)
        # 用总字节估算峰值：重新取一次不现实，改由 synthesize 的块里累积峰值
        peak = res.get("peak", 0)
        res.update(dict(load_ms=round(load_ms, 1), first_chunk_ms=round(first or 99999, 1), total_ms=round(total_ms, 1),
                        audio_s=round(dur, 3), rtf=round(rtf, 4), rss0_mb=round(rss0, 1), rss1_mb=round(rss1, 1),
                        rss_delta_mb=round(rss1 - rss0, 1), bytes=nbytes, chunks=chunks, sr=sr))
    except Exception as e:
        res["error"] = repr(e)
        print("PIPER_ERR", repr(e))
        print("PIPER|n=6|pass=0|fail=6|FAIL")
        return 2

    # 第二次：逐块统计峰值（同时验证稳定性）
    try:
        import numpy as np
        t2 = time.perf_counter(); first2 = None; peak = 0; tot = 0; nb = 0
        for ch in voice.synthesize(a.text, syn_config=cfg):
            if first2 is None:
                first2 = (time.perf_counter() - t2) * 1000.0
            arr = ch.audio_int16_array if hasattr(ch, "audio_int16_array") else np.frombuffer(bytes(ch.audio_int16_bytes), dtype=np.int16)
            nb += len(arr); peak = max(peak, int(np.abs(arr).max()) if len(arr) else 0); tot += 1
        tot_ms2=(time.perf_counter()-t2)*1000.0
        res["first_chunk_ms_warm"] = round(first2 or 99999, 1); res["peak"] = peak; res["chunks_warm"] = tot
        res["total_ms_warm"] = round(tot_ms2,1)
        res["rtf_warm"] = round((tot_ms2/1000.0)/dur,4) if dur>0 else 99
    except Exception as e:
        res["error2"] = repr(e); res["peak"] = 0

    rows = [
        ("P1", "模型加载 ≤ %d ms" % TH["load_ms"], res.get("load_ms", 99999) <= TH["load_ms"], "load=%sms" % res.get("load_ms")),
        ("P2", "首块延迟 ≤ %d ms" % TH["first_chunk_ms"], res.get("first_chunk_ms_warm", res.get("first_chunk_ms", 99999)) <= TH["first_chunk_ms"],
         "cold=%sms warm=%sms" % (res.get("first_chunk_ms"), res.get("first_chunk_ms_warm"))),
        ("P3", "稳态单句 RTF ≤ %.2f" % TH["rtf"], res.get("rtf_warm", 99) <= TH["rtf"], "rtf_warm=%s rtf_cold=%s (%.2fs音频 warm %.0fms)" % (res.get("rtf_warm"), res.get("rtf"), res.get("audio_s", 0), res.get("total_ms_warm", 0))),
        ("P4", "常驻内存增量 ≤ %d MB" % TH["rss_mb"], res.get("rss_delta_mb", 9999) <= TH["rss_mb"], "Δrss=%sMB (%s→%s)" % (res.get("rss_delta_mb"), res.get("rss0_mb"), res.get("rss1_mb"))),
        ("P5", "输出有效音频（峰值 ≥ %d）" % TH["peak"], res.get("peak", 0) >= TH["peak"] and res.get("bytes", 0) > 0, "peak=%s bytes=%s sr=%s" % (res.get("peak"), res.get("bytes"), res.get("sr"))),
    ]
    first_ms = res.get("first_chunk_ms_warm", res.get("first_chunk_ms", 99999))
    route = "可做短句主引擎" if first_ms <= TH["main_switch_ms"] else "只做离线降级（首块>150ms）"
    res["route"] = route
    rows.append(("P6", "路由判定：首块≤150ms 才能替代主链路，否则只做降级", route.startswith("只做离线降级") or first_ms <= TH["main_switch_ms"], route))
    p = sum(1 for r in rows if r[2]); f = len(rows) - p
    res["checks"] = [{"id": r[0], "rule": r[1], "pass": bool(r[2]), "detail": r[3]} for r in rows]
    os.makedirs(os.path.dirname(a.json), exist_ok=True)
    json.dump(res, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for r in rows:
        print("%s | %s | %s | %s" % (r[0], "PASS" if r[2] else "FAIL", r[1], r[3]))
    print("PIPER|n=%d|pass=%d|fail=%d|%s" % (len(rows), p, f, "PASS" if f == 0 else "FAIL"))
    return 0 if f == 0 else 1


if __name__ == "__main__":
    sys.exit(main())