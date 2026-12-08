# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-08 | 第6类五轮：标点分级停顿判据（顿号/逗号/分号/句号/问号各档实测）
"""量一条 wav 里每个标点处的真实静音长度，和 plan.json 的计划值、以及各档阈值对。

来源（与 分句停顿.py v1.1 同一套）：
- ICPhS1999 停顿层级：标点越强，静音越长
  https://www.internationalphoneticassociation.org/icphs-proceedings/ICPhS1999/papers/p14_1569.pdf
- CMU IS2012 短语断层级 https://www.cs.cmu.edu/~awb/papers/IS2012/738_Paper.pdf
- PureTTS 语音导演口径：逗号 150–200ms、分号 250–300ms、句号 350–450ms
  https://puretts.com/guides.html
- piper --sentence-silence 默认 0.2s、可调 https://pypi.org/project/piper-tts-plus/1.3.0/

判据（PASS 需全过）：
  G1 顿号   70–125 ms
  G2 逗号  165–265 ms
  G3 分号  240–350 ms
  G4 句号  380–530 ms
  G5 问号  350–490 ms
  G6 单调递增 顿号 < 逗号 < 分号 < 句号
  G7 实测与计划偏差 ≤ 40 ms（每个接缝都要对得上，不许只对一两个）
  G8 不削波：峰值 ≤ -0.8 dBFS，且无 NaN

用法：
  python -X utf8 标点分级判据.py <x.wav>            # 自动找同名 .plan.json
  python -X utf8 标点分级判据.py <x.wav> --plan a.json
末行：PAUSEGRADE|checks=..|pass=..|fail=..|PASS|FAIL
"""
import io, json, os, sys
import numpy as np
import soundfile as sf

RANGES = {"enum": (70, 125), "comma": (165, 265), "semi": (240, 350),
          "period": (380, 530), "quest": (350, 490)}


def silence_runs(x, sr, frame_ms=5.0, drop_db=32.0, min_ms=40.0):
    """按 5ms 帧算 RMS，低于 (最大帧 - drop_db) 视为静音，返回 [(start_s, end_s)]。"""
    n = max(1, int(sr * frame_ms / 1000.0))
    m = len(x) // n
    if m == 0:
        return []
    r = x[:m * n].reshape(m, n)
    rms = np.sqrt(np.mean(r.astype(np.float64) ** 2, axis=1)) + 1e-12
    db = 20 * np.log10(rms)
    thr = float(np.max(db)) - drop_db
    sil = db < thr
    runs, a = [], None
    for i, s in enumerate(sil):
        if s and a is None:
            a = i
        elif not s and a is not None:
            if (i - a) * frame_ms >= min_ms:
                runs.append((a * frame_ms / 1000.0, i * frame_ms / 1000.0))
            a = None
    if a is not None and (len(sil) - a) * frame_ms >= min_ms:
        runs.append((a * frame_ms / 1000.0, len(sil) * frame_ms / 1000.0))
    return runs


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    wav = sys.argv[1]
    plan_p = wav + ".plan.json"
    if "--plan" in sys.argv:
        plan_p = sys.argv[sys.argv.index("--plan") + 1]
    a, sr = sf.read(wav, dtype="float32")
    if a.ndim > 1:
        a = a.mean(axis=1)
    if not np.all(np.isfinite(a)):
        print("PAUSEGRADE|checks=1|pass=0|fail=1|FAIL")
        sys.exit(1)
    if not os.path.isfile(plan_p):
        print("PAUSEGRADE|checks=1|pass=0|fail=1|FAIL  缺 plan.json: %s" % plan_p)
        sys.exit(1)
    plan = json.load(io.open(plan_p, encoding="utf-8"))
    gaps = plan.get("gaps", [])
    runs = silence_runs(a, sr)

    checks, ok = [], 0

    def add(name, good, detail):
        nonlocal ok
        checks.append((name, bool(good), detail))
        if good:
            ok += 1

    measured = []
    for g in gaps:
        target = g["start"] + g["gap_ms"] / 1000.0 / 2.0   # 计划里 start 是静音起点
        target = g["start"]
        best, bd = None, 1e9
        for (s, e) in runs:
            d = abs(s - target)
            if d < bd:
                best, bd = (s, e), d
        if best is None:
            measured.append((g["kind"], None, g["gap_ms"]))
        else:
            measured.append((g["kind"], (best[1] - best[0]) * 1000.0, g["gap_ms"]))

    for kind, rng in RANGES.items():
        vals = [mm for (k, mm, _) in measured if k == kind]
        if not vals:
            add("G-" + kind, True, "本句无此档，跳过")
            continue
        good = all(v is not None and rng[0] <= v <= rng[1] for v in vals)
        add("G-" + kind, good,
            "%s 实测 %s ms 阈值 %d–%d" % (kind, ["%.0f" % v if v is not None else "缺" for v in vals],
                                        rng[0], rng[1]))

    def one(kind):
        vals = [mm for (k, mm, _) in measured if k == kind]
        return None if not vals else max(vals)

    e, c, s, p = one("enum"), one("comma"), one("semi"), one("period")
    if None in (e, c, s, p):
        add("G6-单调", True, "缺档，跳过")
    else:
        add("G6-单调", e < c < s < p, "顿%.0f<逗%.0f<分%.0f<句%.0f" % (e, c, s, p))

    devs = [(abs(mm - pg) if mm is not None else 999.0) for (_, mm, pg) in measured]
    add("G7-偏差", all(d <= 40.0 for d in devs),
        "最大偏差 %.0f ms（≤40）" % max(devs) if devs else "无接缝")

    pk = float(np.max(np.abs(a)))
    add("G8-不削波", pk <= 0.912, "峰值 %.3f (%.2f dBFS)" % (pk, 20 * np.log10(pk + 1e-12)))

    fail = len(checks) - ok
    print("明细: " + "; ".join("%s=%s(%s)" % (n, "PASS" if g else "FAIL", d) for n, g, d in checks))
    print("PAUSEGRADE|checks=%d|pass=%d|fail=%d|%s" % (len(checks), ok, fail, "PASS" if fail == 0 else "FAIL"))
    sys.exit(0 if fail == 0 else 1)


if __name__ == "__main__":
    main()
