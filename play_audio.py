# -*- coding: utf-8 -*-
"""播放一句合成好的语音：mp3/wav 都行，走系统默认扬声器。

2026-12-18 第35类八轮：ENV 改成 fps 可标（默认 30fps，33.33ms，60/30=2 整除 60Hz，过 EBU R37 +40ms）
（0-100 整数，5 帧滑动平均，−45 dBFS 以下归 0，末帧归 0），
让主程序的嘴型按真实音频响度开合，而不是固定正弦。
"""
import sys
import miniaudio
import numpy as np
import sounddevice as sd

ENV_FPS = 30  # 口型包络帧率：30fps=33.33ms，过 EBU R37 +40ms 且与 60Hz 整除


def build_envelope(a, sr, fps=ENV_FPS, smooth=5, floor_db=-45.0):
    """把音频转成 fps 帧（默认 30fps=33.33ms）的 0-100 嘴型开合包络（纯函数，便于判据脚本复跑）。"""
    x = np.asarray(a, dtype=np.float32)
    if x.ndim == 2:
        x = x.mean(axis=1)
    hop = max(1, int(round(sr / float(fps))))
    n = len(x) // hop
    if n <= 0:
        return []
    rms = np.empty(n, dtype=np.float32)
    for i in range(n):
        seg = x[i * hop:(i + 1) * hop]
        rms[i] = float(np.sqrt(np.mean(seg * seg))) if len(seg) else 0.0
    k = max(1, min(int(smooth), n))
    pad = k // 2
    xp = np.pad(rms, (pad, pad), mode="edge")
    sm = np.convolve(xp, np.ones(k, dtype=np.float32) / k, mode="valid")[:n]
    peak = float(np.max(sm)) if n else 0.0
    if peak <= 1e-6:
        return [0] * n
    env = np.clip(sm / peak, 0.0, 1.0)
    db = 20.0 * np.log10(np.maximum(rms, 1e-9))
    env[db < floor_db] = 0.0
    out = np.rint(env * 100.0).astype(int).tolist()
    if out:
        out[-1] = 0
    return out


def play_file(path, env_only=False, fps=ENV_FPS):
    d = miniaudio.decode_file(path, output_format=miniaudio.SampleFormat.FLOAT32)
    a = np.frombuffer(d.samples, dtype=np.float32).copy()
    ch = int(d.nchannels)
    if ch > 1:
        a = a.reshape(-1, ch)
    sr = int(d.sample_rate)
    # 时长先报给桌面程序：嘴张多久按真实音频长度走，不按字数猜
    dur_ms = int(len(a) / float(sr) * 1000)
    print("DEC|%d" % dur_ms)
    env = build_envelope(a, sr, fps=fps)
    # 2026-12-18 第35类八轮：ENV 带帧率，桌面端不用再猜 24 还是 30
    print("ENV|%d|" % int(fps) + ",".join(str(v) for v in env))
    sys.stdout.flush()
    if env_only:
        return
    sd.play(a, sr)
    # 真正开始出声的这一刻再说 START，嘴就从这里开始动
    print("START")
    sys.stdout.flush()
    sd.wait()


def main():
    if len(sys.argv) < 2:
        print("USAGE: play_audio.py <file.mp3|file.wav> [--env-only]")
        sys.exit(1)
    try:
        env_only = "--env-only" in sys.argv[2:]
        play_file(sys.argv[1], env_only=env_only)
        print("PLAYED" if not env_only else "ENVONLY")
    except Exception as e:
        print("ERR " + repr(e))
        sys.exit(2)


if __name__ == "__main__":
    main()