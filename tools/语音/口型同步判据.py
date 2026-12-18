# -*- coding: utf-8 -*-
# 程序版本：v1.1 | 2026-12-18 | S5 不再写死 320ms，改为 watchdog <185ms（ITU 可接受边界）
"""口型同步判据 S1-S6（Q-286）

S1 包络时间真值：合成两段不同响度声音，首/末有声帧与音频真实起止误差 ≤1 帧（42ms）
S2 真实播放器时间轴：跑 play_audio.py 读 DEC/ENV/START/PLAYED 时间戳，START 落在真播放起点附近，ENV 帧数匹配时长
S3 桌面外播路径：嘴从 START 起、按 (now - start)*24/1000 取帧，到 durMs+120ms 收，不用全局时钟
S4 桌面 SAPI 路径：内存 wav 包络、时长按包络帧数换算，先定起点再 Play，正好睡 durMs
S5 手机时间轴：40ms 节流推流，stop 推 0，页面用 mouthAt 时间戳且 watchdog <185ms（ITU 可接受）
S6 两端开合曲线一致：同一 0-100 电平，阈值都是 2，开合都是 18% 底 + 82% 随电平

用法：python -X utf8 口型同步判据.py
输出末行：MOUTH_SYNC|n=6|pass=X|fail=Y|PASS/FAIL
"""
import importlib.util
import io
import math
import os
import re
import struct
import subprocess
import sys
import tempfile
import time
import wave

ROOT = r"F:\Daodao"
PLAY = os.path.join(ROOT, "play_audio.py")
PET = os.path.join(ROOT, "src", "桌面分身", "pet.cs")
HTML = os.path.join(ROOT, "src", "_apk", "assets", "dao.html")
JAVA = os.path.join(ROOT, "src", "_apk", "src", "com", "daodao", "pet", "DaoBridge.java")


def load_play():
    spec = importlib.util.spec_from_file_location("dao_play_audio_sync", PLAY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def make_sig(sr):
    import numpy as np

    def tone(sec, amp, f=440.0):
        t = np.arange(int(sr * sec), dtype=np.float32) / sr
        return (amp * np.sin(2 * np.pi * f * t)).astype(np.float32)

    def sil(sec):
        return np.zeros(int(sr * sec), dtype=np.float32)

    return np.concatenate([sil(0.25), tone(0.75, 0.15), sil(0.5), tone(0.5, 0.5), sil(0.5)])


def write_test_wav(path, sr=24000):
    # 0.15s 静音 + 0.30s 低音量 440Hz + 0.15s 静音 = 0.60s
    frames = []
    for i in range(int(sr * 0.6)):
        t = i / float(sr)
        v = 0.02 * math.sin(2 * math.pi * 440.0 * t) if 0.15 <= t < 0.45 else 0.0
        frames.append(struct.pack("<h", int(v * 32767)))
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(b"".join(frames))


def main():
    pet = io.open(PET, encoding="utf-8", errors="replace").read()
    html = io.open(HTML, encoding="utf-8", errors="replace").read()
    java = io.open(JAVA, encoding="utf-8", errors="replace").read()
    res = {}

    # S1 包络帧与音频真实时间对齐
    mod = load_play()
    import numpy as np
    sr = 24000
    sig = make_sig(sr)
    env = mod.build_envelope(sig, sr)
    nz = [i for i, v in enumerate(env) if v > 0]
    first_nz = nz[0] if nz else -1
    last_nz = nz[-1] if nz else -1
    exp_len = int(round(len(sig) / float(sr) * 24))
    exp_first = int(round(0.25 * 24))
    exp_last = int(round((0.25 + 0.75 + 0.5 + 0.5) * 24)) - 1
    env_a = env[:int(round((0.25 + 0.75) * 24))]
    env_b = env[int(round((0.25 + 0.75 + 0.5) * 24)):]
    s1 = (
        len(env) == exp_len
        and abs(first_nz - exp_first) <= 1
        and abs(last_nz - exp_last) <= 1
        and max(env_a or [0]) > 0
        and max(env_b or [0]) >= 2 * max(env_a or [1])
    )
    res["S1"] = s1
    s1_detail = "len=%d/%d|first=%d/%d|last=%d/%d|peakA=%d|peakB=%d" % (
        len(env), exp_len, first_nz, exp_first, last_nz, exp_last,
        max(env_a or [0]), max(env_b or [0]))

    # S2 真实播放器 stdout 事件：DEC -> ENV -> START -> PLAYED
    fd, wav = tempfile.mkstemp(suffix=".wav")
    os.close(fd)
    events = []
    rc = -1
    stderr = ""
    try:
        write_test_wav(wav)
        t0 = time.perf_counter()
        pr = subprocess.Popen(
            [sys.executable, "-X", "utf8", PLAY, wav],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, encoding="utf-8", errors="replace", bufsize=1,
        )
        for ln in pr.stdout:
            events.append((time.perf_counter() - t0, ln.strip()))
        rc = pr.wait(timeout=15)
        stderr = pr.stderr.read() or ""
    finally:
        try:
            os.remove(wav)
        except OSError:
            pass

    names = [ln for _, ln in events]
    def find_idx(prefix):
        for i, ln in enumerate(names):
            if ln.startswith(prefix):
                return i
        return -1

    i_dec, i_env, i_sta, i_ply = find_idx("DEC|"), find_idx("ENV|"), find_idx("START"), find_idx("PLAYED")
    s2 = False
    s2_detail = "rc=%d|n=%d" % (rc, len(events))
    if rc == 0 and i_dec >= 0 and i_env > i_dec and i_sta > i_env and i_ply > i_sta:
        dur = int(names[i_dec][4:] or "0")
        ev = [int(x) for x in names[i_env][4:].split(",") if x.strip() != ""]
        want = int(round(dur * 24 / 1000.0))
        t_env = events[i_env][0]
        t_sta = events[i_sta][0]
        t_ply = events[i_ply][0]
        prep_ms = (t_sta - t_env) * 1000.0
        live_ms = (t_ply - t_sta) * 1000.0
        s2 = (
            dur == 600
            and abs(len(ev) - want) <= 1
            and max(ev or [0]) >= 80
            and ev[-1] == 0
            and 0.0 <= prep_ms <= 1500.0
            and 0.55 * dur <= live_ms <= dur + 800.0
        )
        s2_detail += "|dur=%d|env=%d/%d|max=%d|prep=%.0fms|live=%.0fms" % (
            dur, len(ev), want, max(ev or [0]), prep_ms, live_ms)
    elif stderr:
        s2_detail += "|err=" + stderr[:160].replace("\n", " ")
    res["S2"] = s2

    # S3 桌面外播路径：START 起算，按已过毫秒取 24fps 帧
    start_branch = re.search(
        r'else if \(ln\.StartsWith\("START"\)\)\s*\{[^}]*?speakMouthStart\s*=\s*Environment\.TickCount\s*;',
        pet, re.S,
    ) is not None
    res["S3"] = (
        start_branch
        and "speakMouthUntil = speakMouthStart + (durMs > 0 ? durMs : estMs) + 120;" in pet
        and "if (nowM >= speakMouthStart && nowM <= speakMouthUntil)" in pet
        and "int eIdx = (nowM - speakMouthStart) * 24 / 1000;" in pet
        and re.search(r"nowM\s*\*\s*24\s*/\s*1000", pet) is None
    )

    # S4 桌面 SAPI 路径：内存 wav 包络，时长由包络帧数定，起点先定再 Play
    sapi = pet[pet.find("bool SapiSay("):pet.find("bool SapiSay(") + 3500]
    res["S4"] = (
        "int[] env = EnvFromWavBytes(wav);" in sapi
        and "durMs = env.Length * 1000 / 24;" in sapi
        and "speakMouthStart = Environment.TickCount + 8;" in sapi
        and "speakMouthUntil = speakMouthStart + durMs + 80;" in sapi
        and sapi.find("speakMouthStart = Environment.TickCount + 8;") < sapi.find("sp.Play();")
        and "System.Threading.Thread.Sleep(durMs);" in sapi
    )

    # S5 手机时间轴：40ms 节流、停播推 0、watchdog <185ms（不写死数值，避免改参数就漂移）
    wd_m = re.search(r"\(performance\.now\(\)\s*-\s*mouthAt\)\s*<\s*(\d+)", html)
    wd_val = int(wd_m.group(1)) if wd_m else -1
    res["S5"] = (
        "if (now - mouthPushAt < 40) return;" in java
        and "pushMouth(lv);" in java
        and "pushMouth(0);" in java
        and "mouthAt = performance.now()" in html
        and 0 < wd_val < 185
    )

    # S6 两端电平口径与开合曲线一致
    res["S6"] = (
        "eM <= 0.02f ? 0f : (0.18f + 0.82f * eM)" in pet
        and "mouthLevel > 2" in html
        and "0.18 + 0.82 * (mouthLevel / 100)" in html
    )

    fails = [k for k in sorted(res) if not res[k]]
    print("DETAIL|" + s1_detail)
    print("DETAIL2|" + s2_detail)
    print("MOUTH_SYNC_DETAIL|" + "|".join(
        "%s=%s" % (k, "PASS" if res[k] else "FAIL") for k in sorted(res)))
    print("MOUTH_SYNC|n=%d|pass=%d|fail=%d|%s" % (
        len(res), len(res) - len(fails), len(fails), "PASS" if not fails else "FAIL"))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())