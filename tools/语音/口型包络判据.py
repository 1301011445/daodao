# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-18 | 第35类二轮：播放器 RMS 包络 → 桌面端口型 判据
"""口型包络判据 E1-E6

E1 play_audio.py 输出 ENV| 且参数为 24fps / 5帧平滑 / -45dB 静音门
E2 pet.cs 解析 ENV| 并写入 speakEnv
E3 pet.cs 渲染端用 speakEnv[eIdx]/100f 驱动开合，保留正弦兜底，PlayOne 清空；SAPI 短句也走 wav 包络
E4 合成信号：0.5s静音+1s 440Hz+0.5s静音 → 首段全0、峰值>=80、末帧0、帧数=48
E5 真实 TTS 样本：有包络、峰值>=80、静音处为0、末帧0
E6 全静音输入返回全0；相同输入两次结果完全一致（确定性）

用法：python -X utf8 口型包络判据.py
输出末行：LIPSYNC_ENV|n=6|pass=X|fail=Y|PASS/FAIL
"""
import io
import os
import re
import sys
import wave
import importlib.util

ROOT = r"F:\Daodao"
PLAY = os.path.join(ROOT, "play_audio.py")
PET = os.path.join(ROOT, "src", "桌面分身", "pet.cs")
REAL_WAV = os.path.join(ROOT, "_tts_probe.wav")


def load_play():
    spec = importlib.util.spec_from_file_location("dao_play_audio", PLAY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read_wav_f32(path):
    with wave.open(path, "rb") as w:
        n, ch, sw, sr = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
        raw = w.readframes(n)
    if sw != 2:
        raise ValueError("需要 16bit wav")
    import numpy as np
    a = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1)
    return a, sr


def main():
    src = io.open(PLAY, encoding="utf-8").read()
    pet = io.open(PET, encoding="utf-8").read()
    res = {}

    res["E1"] = (
        'print("ENV|"' in src
        and "fps=24" in src
        and "smooth=5" in src
        and "floor_db=-45.0" in src
    )

    parse = re.search(r'ln\.StartsWith\("ENV\|"\)', pet) is not None
    assign = re.search(r"speakEnv\s*=\s*ev\s*;", pet) is not None
    res["E2"] = parse and assign

    use_env = "speakEnv[eIdx] / 100f" in pet or "speakEnv[eIdx]/100f" in pet
    has_fallback = "0.22f + 0.78f * sM" in pet
    cleared = re.search(r"speakEnv\s*=\s*null\s*;\s*\r?\n\s*try", pet) is not None
    sapi_env = (
        "EnvFromWavBytes(wav)" in pet
        and "SetOutputToWaveStream(ms)" in pet
        and "System.Media.SoundPlayer(ms)" in pet
    )
    res["E3"] = use_env and has_fallback and cleared and sapi_env

    mod = load_play()
    import numpy as np
    sr = 48000
    t = np.arange(sr, dtype=np.float32) / sr
    tone = (0.5 * np.sin(2 * np.pi * 440.0 * t)).astype(np.float32)
    sig = np.concatenate([np.zeros(sr // 2, dtype=np.float32), tone, np.zeros(sr // 2, dtype=np.float32)])
    env = mod.build_envelope(sig, sr)
    ok_len = len(env) == 48
    ok_head = all(v == 0 for v in env[:8])
    ok_peak = (max(env) if env else 0) >= 80
    ok_tail = bool(env) and env[-1] == 0
    jumps = [abs(env[i + 1] - env[i]) for i in range(len(env) - 1)] if env else [999]
    ok_smooth = max(jumps) <= 70
    res["E4"] = ok_len and ok_head and ok_peak and ok_tail and ok_smooth

    if os.path.exists(REAL_WAV):
        a, sr2 = read_wav_f32(REAL_WAV)
        env2 = mod.build_envelope(a, sr2)
        res["E5"] = (
            len(env2) >= 10
            and max(env2) >= 80
            and env2[-1] == 0
            and (sum(1 for v in env2 if v == 0) / float(len(env2))) >= 0.05
        )
    else:
        env2 = []
        res["E5"] = False

    env_zero = mod.build_envelope(np.zeros(sr, dtype=np.float32), sr)
    env_a = mod.build_envelope(sig, sr)
    env_b = mod.build_envelope(sig, sr)
    res["E6"] = (len(env_zero) > 0 and all(v == 0 for v in env_zero) and env_a == env_b)

    fails = [k for k in sorted(res) if not res[k]]
    npass = len(res) - len(fails)
    print("LIPSYNC_ENV_DETAIL|" + "|".join(
        "%s=%s" % (k, "PASS" if res[k] else "FAIL") for k in sorted(res)
    ))
    print("E4_DETAIL|len=%d|max=%d|first=%s|last=%d|maxjump=%d" % (
        len(env), max(env) if env else -1, env[0] if env else -1,
        env[-1] if env else -1, max(jumps)))
    if env2:
        print("E5_DETAIL|frames=%d|max=%d|zero=%.2f|last=%d" % (
            len(env2), max(env2),
            sum(1 for v in env2 if v == 0) / float(len(env2)), env2[-1]))
    print("LIPSYNC_ENV|n=%d|pass=%d|fail=%d|%s" % (
        len(res), npass, len(fails), "PASS" if not fails else "FAIL"))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())