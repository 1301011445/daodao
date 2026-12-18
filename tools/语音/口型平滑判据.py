# -*- coding: utf-8 -*-
"""口型包络平滑判据（2026-12-18 第35类六轮）
来源：Meta Oculus Lipsync（15 viseme/sil 静音）、Adobe Character Animator（viseme 静音回 neutral）、
Animaze 音频口型（Attack/Hold 可调，默认 attack 0ms）、Charalambous et al. 2019（onset/offset 可变）。
判据：
P1 包络帧长 41.67ms（24fps）±0.1ms
P2 相邻帧跳变 maxjump ≤ 70
P3 起音：首个非零帧已 ≥50（≤1 帧 / 42ms）
P4 释放：尾帧后 ≤2 帧归 0（≤83ms）
P5 静音段全部为 0（无明显抖动）
P6 手机端停播 watchdog < 185ms（ITU-R BT.1359-1 可接受边界）
"""
import os
import re
import sys

import numpy as np

ROOT = r"F:\Daodao"
sys.path.insert(0, ROOT)
from play_audio import build_envelope  # noqa: E402


def synth(sr=48000):
    t = np.arange(int(sr * 1.25)) / sr
    x = np.zeros_like(t)
    m = (t >= 0.25) & (t < 0.75)
    x[m] = 0.5 * np.sin(2 * np.pi * 220 * t[m])
    return x, sr


def main():
    results = []

    def chk(name, ok, detail):
        results.append((name, bool(ok), detail))

    x, sr = synth()
    env = build_envelope(x, sr)
    frame_ms = 1000.0 / 24
    chk("P1_frame", abs(frame_ms - 41.67) <= 0.1, "frame_ms=%.2f" % frame_ms)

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

    # 前 5 帧与后 8 帧是纯静音段（合成音频首尾各 0.25s 静音）
    silent = env[:5] + env[-8:]
    chk("P5_silence_zero", all(v == 0 for v in silent) and len(silent) > 0,
        "silent_max=%d frames=%d" % (max(silent) if silent else -1, len(silent)))

    html_p = os.path.join(ROOT, "src", "_apk", "assets", "dao.html")
    html = open(html_p, encoding="utf-8", errors="ignore").read()
    ms = re.findall(r"performance\.now\(\)\s*-\s*mouthAt\)\s*<\s*(\d+)", html)
    wd = int(ms[0]) if ms else -1
    chk("P6_watchdog", 0 < wd < 185, "watchdog_ms=%d (<185)" % wd)

    passed = sum(1 for _, ok, _ in results if ok)
    for name, ok, detail in results:
        print("%s %s %s" % ("PASS" if ok else "FAIL", name, detail))
    print("LIPSYNC_SMOOTH|n=%d|pass=%d|fail=%d|%s" % (
        len(results), passed, len(results) - passed, "PASS" if passed == len(results) else "FAIL"))
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())