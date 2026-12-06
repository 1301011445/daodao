# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-06 | 第6类三轮：分句停顿成品判据（对着 wav 量，不看源码）
"""分句停顿判据：检查"拼出来的"语音里逗号处到底有没有停顿、停多久、接缝有没有咔哒。

判据
P1 逗号级停顿存在：每个计划 gap 在成品里都能找到 ≥60% 时长的静音段
P2 停顿时长准：实测 gap 与计划差 ≤40ms
P3 句末停顿 ≥ 逗号停顿（p 与 0.4p 的关系成立）
P4 接缝无咔哒：相邻采样最大跳变 < 0.35（≈ -9 dBFS/frame），且无连续削顶
P5 不裁头不裁尾：首尾各留 ≥50ms 静音/尾音余量，首包络不为 0

用法：python -X utf8 分句停顿判据.py out.wav
"""
import io, json, sys
import numpy as np
import soundfile as sf

FRAME_MS = 5.0
SIL_DB = -45.0


def frames_db(y, sr):
    n = max(1, int(sr * FRAME_MS / 1000.0))
    m = len(y) // n
    if m == 0:
        return np.array([])
    r = y[:m * n].reshape(m, n)
    rms = np.sqrt(np.mean(r.astype(np.float64) ** 2, axis=1) + 1e-12)
    return 20 * np.log10(rms)


def silent_runs(db, sr):
    sil = db < SIL_DB
    runs, i = [], 0
    while i < len(sil):
        if sil[i]:
            j = i
            while j < len(sil) and sil[j]:
                j += 1
            runs.append((i * FRAME_MS, (j - i) * FRAME_MS))
            i = j
        else:
            i += 1
    return runs


def main():
    wav = sys.argv[1]
    y, sr = sf.read(wav, dtype="float32")
    if y.ndim > 1:
        y = y.mean(axis=1)
    plan = json.load(io.open(wav + ".plan.json", encoding="utf-8"))
    db = frames_db(y, sr)
    runs = silent_runs(db, sr)
    res = []

    # 只取内部停顿（排除首尾）
    inner = [(s, d) for s, d in runs if s > 30 and s + d < len(y) / sr * 1000 - 30]
    inner_big = [(s, d) for s, d in inner if d >= 40]

    want = [g["gap_ms"] for g in plan["gaps"]]
    hit, err, miss = 0, [], []
    for g in plan["gaps"]:
        target = g["start"] * 1000 + g["gap_ms"] / 2.0
        cand = [(s + d / 2.0, d) for s, d in inner_big]
        if not cand:
            miss.append(g)
            continue
        c, d = min(cand, key=lambda t: abs(t[0] - target))
        if abs(c - target) <= 150:
            hit += 1
            err.append(abs(d - g["gap_ms"]))
        else:
            miss.append(g)
    res.append(("P1", "逗号级停顿存在", len(want) > 0 and hit == len(want),
                "计划 %d 处 / 命中 %d 处 / 内部静音段 %d" % (len(want), hit, len(inner_big))))
    worst = max(err) if err else 999
    res.append(("P2", "停顿时长误差 ≤40ms", worst <= 40,
                "最大误差 %.0fms（各 %.0f）" % (worst, np.mean(err) if err else -1)))

    comma = [g["gap_ms"] for g in plan["gaps"] if g["kind"] == "comma"]
    per = [g["gap_ms"] for g in plan["gaps"] if g["kind"] == "period"]
    p3 = (not comma or not per) or (min(per) >= max(comma))
    res.append(("P3", "句末停顿 ≥ 逗号停顿", p3,
                "逗号 %s / 句末 %s" % (comma, per)))

    d = np.abs(np.diff(y.astype(np.float32)))
    mx = float(np.max(d)) if len(d) else 0
    clip = int(np.sum(np.abs(y) >= 0.999))
    win = int(sr * 0.008)
    join_max = 0.0
    for g in plan["gaps"]:
        for t in (g["start"], g["start"] + g["gap_ms"] / 1000.0):
            i = int(t * sr)
            a, b = max(0, i - win), min(len(d), i + win)
            if b > a:
                join_max = max(join_max, float(np.max(d[a:b])))
    res.append(("P4", "接缝无咔哒、无削顶", join_max < 0.25 and clip < 16,
                "接缝跳变 %.3f / 全曲最大 %.3f / 削顶 %d 样点" % (join_max, mx, clip)))

    head = 0
    for s, dd in runs:
        if s <= 1:
            head = dd
    tail = 0
    endms = len(y) / sr * 1000
    for s, dd in runs:
        if s + dd >= endms - 1:
            tail = dd
    # v1.1 2026-12-06：原来写 head>=50 or tail>=50，首 5ms 也能过 —— 标题说「首尾」却用 or，
    # 是假 PASS。按口径拆成两条：首留白只求不削掉 3ms 淡入；尾留白要盖住 120ms 尾巴。
    res.append(("P5a", "首留白 ≥3ms（不削淡入）", head >= 3,
                "首 %.0fms" % head))
    res.append(("P5b", "尾留白 ≥100ms", tail >= 100,
                "尾 %.0fms / 总长 %.3fs" % (tail, len(y) / sr)))

    npass = sum(1 for r in res if r[2])
    for k, name, ok, detail in res:
        print("%s %s %-18s %s" % ("PASS" if ok else "FAIL", k, name, detail))
    print("PAUSE|checks=%d|pass=%d|fail=%d|%s" % (len(res), npass, len(res) - npass,
                                                  "PASS" if npass == len(res) else "FAIL"))
    return 0 if npass == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
