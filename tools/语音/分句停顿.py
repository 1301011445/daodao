# -*- coding: utf-8 -*-
# 程序版本：v1.1 | 2026-12-08 | 第6类五轮：标点分级停顿（顿号/逗号/分号/句号/问号各按边界强度给不同静音）
"""把一句话按 、，； 切成小句分别合成，再按韵律规则插入静音拼成一条音频。

口径（2026-12-08 第6类五轮改成标点分级，不再一刀切 0.4p）
- 边界强度越大静音越长：顿号 95ms < 逗号 210ms < 分号 290ms < 句号 450ms（问号 410ms）
- 依据 ICPhS1999 停顿层级、CMU IS2012 短语断层级、PureTTS 语音导演口径（值见下方 GAP_MS 注释）
- 拼接处 3ms 淡入 / 12ms 淡出 + 120ms 尾巴
- edge-tts 合成 + ffmpeg 解码，单声道 24kHz PCM16

用法：
  python -X utf8 分句停顿.py "文字" out.wav [--p 0.30]   # p 是句号档基准，其余档按比例缩放
输出：out.wav 与 out.wav.plan.json（每个停顿的计划位置与时长）
"""
import io, json, os, re, subprocess, sys, tempfile, asyncio
import numpy as np
import soundfile as sf

FFMPEG = r"F:\Daodao\tools\_py_libs\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v9.0.2.exe"
VOICE = "zh-CN-XiaoxiaoNeural"
RATE = "+0%"
PITCH = "+0Hz"
SR = 24000

# 分句：在标点处切开，标点留在前一段，记录它是什么标点
SPLIT_RE = re.compile(r"([^、，；。！？…]+[、，；。！？…]?)")

# 标点分级停顿（第6类五轮，2026-12-08）：按边界强度分五档，不再一刀切 0.4p
# 依据：ICPhS1999 认为停顿时长应反映文本/边界层级（标点越强越长）
#       https://www.internationalphoneticassociation.org/icphs-proceedings/ICPhS1999/papers/p14_1569.pdf
#       CMU IS2012 短语断层级与风格化停顿 https://www.cs.cmu.edu/~awb/papers/IS2012/738_Paper.pdf
#       PureTTS 语音导演口径：逗号 150–200ms、分号/破折号 250–300ms、句号 350–450ms
#       https://puretts.com/guides.html
# 基准 p=0.30s；--p 按比例整体缩放，语速档位改 p 时所有档同步收放
GAP_MS = {"enum": 95.0, "comma": 210.0, "semi": 290.0, "period": 450.0,
          "quest": 410.0, "none": 60.0}
BASE_P = 0.30


def split_clauses(text):
    out = []
    for m in SPLIT_RE.finditer(text):
        s = m.group(1).strip()
        if not s:
            continue
        tail = s[-1]
        if tail == "、":
            kind = "enum"          # 顿号：并列列举，最短
        elif tail == "，":
            kind = "comma"
        elif tail == "；":
            kind = "semi"
        elif tail == "？":
            kind = "quest"
        elif tail in "。！…":
            kind = "period"
        else:
            kind = "none"
        out.append((s, kind))
    return out


def synth(text, out_mp3):
    import edge_tts
    async def go():
        c = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH)
        await c.save(out_mp3)
    asyncio.run(go())


def decode(mp3, wav):
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", mp3,
                    "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le", wav],
                   check=True, creationflags=0x08000000)


def trim_silence(x, sr, thr_db=-45.0, keep_ms=10.0):
    """edge-tts 每段自带 400ms 上下留白（实测 440–520ms），拼之前必须剪掉，
    否则逗号处会变成 0.5s 的大喘气，规划好的 0.4p 根本对不上。"""
    n = max(1, int(sr * 0.005))
    m = len(x) // n
    if m == 0:
        return x
    r = x[:m * n].reshape(m, n)
    db = 20 * np.log10(np.sqrt(np.mean(r.astype(np.float64) ** 2, axis=1)) + 1e-12)
    peak = float(np.max(db))
    idx = np.where(db > max(thr_db, peak - 40.0))[0]
    if len(idx) == 0:
        return x
    keep = int(sr * keep_ms / 1000.0)
    a = max(0, idx[0] * n - keep)
    b = min(len(x), (idx[-1] + 1) * n + keep)
    return x[a:b]


def fade(x, fin_ms=3.0, fout_ms=12.0):
    n_in = max(1, int(SR * fin_ms / 1000.0))
    n_out = max(1, int(SR * fout_ms / 1000.0))
    if len(x) < n_in + n_out + 10:
        return x
    x = x.astype(np.float32).copy()
    x[:n_in] *= np.linspace(0, 1, n_in, dtype=np.float32)
    x[-n_out:] *= np.linspace(1, 0, n_out, dtype=np.float32)
    return x


def build(text, out_wav, p=0.30, tail_ms=120):
    clauses = split_clauses(text)
    if not clauses:
        raise SystemExit("没有可合成的文字")
    tmp = tempfile.mkdtemp(prefix="dao_pause_")
    segs, plan = [], []
    pos = 0
    for i, (s, kind) in enumerate(clauses):
        mp3 = os.path.join(tmp, "s%02d.mp3" % i)
        wav = os.path.join(tmp, "s%02d.wav" % i)
        synth(s, mp3)
        decode(mp3, wav)
        a, sr = sf.read(wav, dtype="float32")
        if a.ndim > 1:
            a = a.mean(axis=1)
        a = trim_silence(a.astype(np.float32), sr)
        segs.append(fade(a))
        pos += len(a)
        if i < len(clauses) - 1:
            gap = GAP_MS.get(kind, GAP_MS["none"]) / 1000.0 * (p / BASE_P)
            n = int(SR * gap)
            plan.append({"after": s, "kind": kind, "start": round(pos / SR, 3),
                         "gap_ms": round(gap * 1000, 1)})
            segs.append(np.zeros(n, dtype=np.float32))
            pos += n
    segs.append(np.zeros(int(SR * tail_ms / 1000.0), dtype=np.float32))
    y = np.concatenate(segs)
    peak = float(np.max(np.abs(y))) or 1.0
    y = (y / peak * 0.891).astype(np.float32)  # -1 dBFS
    sf.write(out_wav, y, SR, subtype="PCM_16")
    with io.open(out_wav + ".plan.json", "w", encoding="utf-8") as f:
        json.dump({"text": text, "p": p, "dur": round(len(y) / SR, 3),
                   "clauses": [c[0] for c in clauses], "gaps": plan},
                  f, ensure_ascii=False, indent=1)
    print("BUILD|clauses=%d|gaps=%d|dur=%.3fs|%s" % (len(clauses), len(plan), len(y) / SR, out_wav))
    return out_wav


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    text = sys.argv[1]
    if os.path.isfile(text):                      # pet.cs 传的是 key.txt 路径
        text = io.open(text, encoding="utf-8").read()
    p = 0.30
    if "--p" in sys.argv:
        p = float(sys.argv[sys.argv.index("--p") + 1])
    if "--voice" in sys.argv:
        VOICE = sys.argv[sys.argv.index("--voice") + 1]
    if "--rate" in sys.argv:
        RATE = sys.argv[sys.argv.index("--rate") + 1]
    if "--pitch" in sys.argv:
        PITCH = sys.argv[sys.argv.index("--pitch") + 1]
    build(text, sys.argv[2], p=p)
