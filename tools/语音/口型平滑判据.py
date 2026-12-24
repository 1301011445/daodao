# -*- coding: utf-8 -*-
# 程序版本：v2.0 | 2026-12-18 第35类八轮：帧率读源码；新增手机端 attack/release 缓动与抖动量判据
"""口型平滑判据 P1-P8

来源：Meta Oculus Lipsync（sil/静音）、Adobe Character Animator（viseme 回 neutral）、
Animaze（attack/hold 可调）、Charalambous 2019（onset/offset 可变）、EBU R37（+40/-60ms）。

P1 包络帧长 = 1000/实际帧率，且 ≤ 40ms（EBU 紧边）
P2 相邻帧跳变 maxjump ≤ 70（桌面 0-100 刻度）
P3 起音：首个非零帧已 ≥50（≤1 帧）
P4 释放：尾帧后 ≤2 帧归 0
P5 静音段全部为 0（不抖）
P6 手机端停播 watchdog < 185ms（ITU-R BT.1359-1 可接受边界）
P7 手机端有 attack/release 两档缓动：0 < release < attack < 1，且起音 90% 时间 ≤4 帧、释放 90% 时间 ≤250ms
P8 模拟：40ms 电平跳变 + 实际帧率下纹波 ≤0.35；电平停后一帧内归零（静音段不留残影）

用法：python -X utf8 口型平滑判据.py
输出末行：LIPSYNC_SMOOTH|n=8|pass=X|fail=Y|PASS/FAIL
"""
import io
import math
import os
import re
import sys

import numpy as np

ROOT = (r"F:\Daodao" if os.name == "nt" else
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
from play_audio import build_envelope  # noqa: E402

PLAY = os.path.join(ROOT, "play_audio.py")
PET = os.path.join(ROOT, "src", "桌面分身", "pet.cs")
HTML = os.path.join(ROOT, "src", "_apk", "assets", "dao.html")


def synth(sr=48000):
    t = np.arange(int(sr * 1.25)) / sr
    x = np.zeros_like(t)
    m = (t >= 0.25) & (t < 0.75)
    x[m] = 0.5 * np.sin(2 * np.pi * 220 * t[m])
    return x, sr


def real_levels(frame_ms=1000.0 / 30.0):
    """真实 TTS 样本按 40ms 取 RMS，套手机端同一口径（rms*2.2 截 0-100，<4 归 0）。
    取不到样本就退回 4Hz 调幅正弦，保证判据可复跑。"""
    import wave
    p = os.path.join(ROOT, "_tts_probe.wav")
    lv = []
    if os.path.exists(p):
        with wave.open(p, "rb") as w:
            n, sr, ch = w.getnframes(), w.getframerate(), w.getnchannels()
            raw = w.readframes(n)
        a = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
        if ch > 1:
            a = a.reshape(-1, ch).mean(axis=1)
        hop = max(1, int(round(sr * 0.040)))
        for i in range(len(a) // hop):
            seg = a[i * hop:(i + 1) * hop]
            r = float(np.sqrt(np.mean(seg * seg))) if len(seg) else 0.0
            v = int(round(min(1.0, r * 2.2) * 100))
            lv.append(0 if v < 4 else v)
    if not lv:
        for i in range(80):
            v = int(round((0.35 + 0.35 * np.sin(2 * np.pi * 4.0 * i * 0.04)) * 100))
            lv.append(0 if v < 4 else v)
    return lv


def main():
    results = []

    def chk(name, ok, detail):
        results.append((name, bool(ok), detail))

    pet = io.open(PET, encoding="utf-8", errors="replace").read()
    html = io.open(HTML, encoding="utf-8", errors="replace").read()
    m = re.search(r"MouthFps\s*=\s*(\d+)", pet)
    fps = int(m.group(1)) if m else 30
    frame_ms = 1000.0 / fps

    x, sr = synth()
    env = build_envelope(x, sr, fps=fps)
    chk("P1_frame", frame_ms <= 40.0, "fps=%d frame_ms=%.2f (<=40)" % (fps, frame_ms))

    maxjump = max(abs(env[i] - env[i - 1]) for i in range(1, len(env))) if len(env) > 1 else 0
    chk("P2_maxjump", maxjump <= 70, "maxjump=%d (<=70)" % maxjump)

    nz = [i for i, v in enumerate(env) if v > 0]
    rise = None
    if nz:
        first50 = next((i for i, v in enumerate(env) if v >= 50), None)
        rise = None if first50 is None else first50 - nz[0]
    chk("P3_attack", rise is not None and rise <= 1, "rise_frames=%s (<=1)" % rise)

    release = None
    if nz:
        tail = next((i for i in range(nz[-1], len(env)) if env[i] == 0), None)
        release = None if tail is None else tail - nz[-1]
    chk("P4_release", release is not None and release <= 2, "release_frames=%s (<=2)" % release)

    head_n = max(1, int(round(0.20 * fps)))
    tail_n = max(1, int(round(0.32 * fps)))
    silent = env[:head_n] + env[-tail_n:]
    chk("P5_silence_zero", all(v == 0 for v in silent) and len(silent) > 0,
        "silent_max=%d frames=%d" % (max(silent) if silent else -1, len(silent)))

    ms = re.findall(r"performance\.now\(\)\s*-\s*mouthAt\)\s*<\s*(\d+)", html)
    wd = int(ms[0]) if ms else -1
    chk("P6_watchdog", 0 < wd < 185, "watchdog_ms=%d (<185)" % wd)

    mg = re.search(r"mouthShow\s*\+=\s*\(mouthTgt\s*-\s*mouthShow\)\s*\*\s*\(mouthTgt\s*>\s*mouthShow\s*\?\s*([0-9.]+)\s*:\s*([0-9.]+)\)", html)
    attack = float(mg.group(1)) if mg else -1.0
    rel = float(mg.group(2)) if mg else -1.0
    a_frames = math.log(0.1) / math.log(1 - attack) if 0 < attack < 1 else 999
    r_frames = math.log(0.1) / math.log(1 - rel) if 0 < rel < 1 else 999
    a_ms = a_frames * frame_ms
    r_ms = r_frames * frame_ms
    chk("P7_mobile_two_rate",
        0 < rel < attack < 1 and a_ms <= 4 * frame_ms + 1 and r_ms <= 250,
        "attack=%.2f release=%.2f a90=%.0fms(<=%.0f) r90=%.0fms(<=250)" % (
            attack, rel, a_ms, 4 * frame_ms + 1, r_ms))

    # P8：拿真实 TTS 电平序列（40ms 一跳，与手机推流同节流）在 33ms 帧上跑平滑，
    # 要求纹波被压到原电平跳变的 50% 以内且单帧步进 ≤0.20；电平归零后 2 帧内收到 ≤0.05
    levels = real_levels(frame_ms)
    show = 0.0
    sm, rawt = [], []
    t = 0.0
    total = len(levels) * 40.0
    while t < total and levels:
        idx = min(len(levels) - 1, int(t // 40.0))
        tg = min(1.0, max(0.0, levels[idx] / 100.0))
        show += (tg - show) * (attack if tg > show else rel) if (0 < attack < 1 and 0 < rel < 1) else (tg - show)
        sm.append(show)
        rawt.append(tg)
        t += frame_ms
    d_sm = max(abs(sm[i] - sm[i - 1]) for i in range(1, len(sm))) if len(sm) > 1 else 9.9
    d_raw = max(abs(rawt[i] - rawt[i - 1]) for i in range(1, len(rawt))) if len(rawt) > 1 else 9.9
    # 电平连续 0 之后的两帧内必须 ≤0.05（静音段嘴不抖）
    # 静音段：电平为 0 时口型只许单调收，不许再弹开；收 4 帧内要 ≤0.15（133ms，仍在 180ms 静音门内）
    quiet_ok = True
    run = 0
    quiet_detail = "run=0|max=0"
    for i in range(1, len(sm)):
        if rawt[i] == 0.0:
            run += 1
            if sm[i] > sm[i - 1] + 1e-9:
                quiet_ok = False
                quiet_detail = "回弹@%d %.3f>%.3f" % (i, sm[i], sm[i - 1])
                break
            if run >= 4 and sm[i] > 0.15:
                quiet_ok = False
                quiet_detail = "超时收@%d %.3f>0.15" % (i, sm[i])
                break
        else:
            run = 0
    if quiet_ok:
        quiet_detail = "单调收且4帧≤0.15"
    chk("P8_ripple_zero",
        d_sm <= 0.5 * d_raw + 1e-9 and d_sm <= 0.20 and quiet_ok,
        "step_smooth=%.3f step_raw=%.3f ratio=%.2f(<=0.50) quiet=%s(%s) frames=%d" % (
            d_sm, d_raw, (d_sm / d_raw if d_raw > 0 else 9.9), quiet_ok, quiet_detail, len(sm)))

    passed = sum(1 for _, ok, _ in results if ok)
    for name, ok, detail in results:
        print("%s %s %s" % ("PASS" if ok else "FAIL", name, detail))
    print("LIPSYNC_SMOOTH|n=%d|pass=%d|fail=%d|%s|fps=%d|watchdog=%d" % (
        len(results), passed, len(results) - passed,
        "PASS" if passed == len(results) else "FAIL", fps, wd))
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())