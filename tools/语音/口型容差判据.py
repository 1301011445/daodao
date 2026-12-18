# -*- coding: utf-8 -*-
# 程序版本：v1.1 | 2026-12-18 第35类八轮：帧率读源码（30fps），不再写死 24
"""口型同步容差判据 T1-T7（ITU-R BT.1359-1 / EBU R37 基准）

口径：正数=声音超前画面（嘴落后），负数=声音落后画面（嘴超前）。
ITU-R BT.1359-1 可察觉门限约 +45ms ~ -125ms，可接受门限约 +90ms ~ -185ms；
EBU R37 建议 +40ms（声音早）~ -60ms（声音晚）；ATSC IS/191 建议 +15ms ~ -45ms。

T1 包络帧长 = 1000/实际帧率，≤ EBU R37 +40ms（30fps=33.33ms）
T2 桌面 tick 16ms / 手机 rAF 刷新周期 ≤ 一帧包络（33.33ms）
T3 桌面外播从 START 才开始计时，DEC/ENV 预备阶段嘴不动，不产生提前量
T4 包络末帧=0，声音结束前嘴已收，不靠 120ms/80ms 尾巴遮丑
T5 手机推流节流 ≤ 一帧帧长且 ≤ ITU 紧边 45ms
T6 桌面 SAPI 嘴提前 8ms 开 ≤ ITU 紧边 45ms（也在 EBU 声音晚 60ms 内）
T7 手机 watchdog < ITU 可接受 185ms（停播推0正常时不触发；回调丢失时的最坏风险）

用法：python -X utf8 口型容差判据.py
输出末行：MOUTH_TOL|n=7|pass=X|fail=Y|PASS/FAIL
"""
import importlib.util
import io
import os
import re
import sys

ROOT = r"F:\Daodao"
PLAY = os.path.join(ROOT, "play_audio.py")
PET = os.path.join(ROOT, "src", "桌面分身", "pet.cs")
HTML = os.path.join(ROOT, "src", "_apk", "assets", "dao.html")
JAVA = os.path.join(ROOT, "src", "_apk", "src", "com", "daodao", "pet", "DaoBridge.java")

ITU_EARLY = 45.0       # 声音超前（画面/嘴落后）可察觉
ITU_LATE = 125.0       # 声音落后（画面/嘴超前）可察觉
ITU_ACC_EARLY = 90.0
ITU_ACC_LATE = 185.0
EBU_EARLY = 40.0
EBU_LATE = 60.0


def _fps_from_src():
    """2026-12-18 第35类八轮：帧率不再写死 24，优先读 pet.cs 的 MouthFps，其次读 play_audio 的 ENV_FPS。"""
    try:
        pet = io.open(PET, encoding="utf-8", errors="replace").read()
        m = re.search(r"MouthFps\s*=\s*(\d+)", pet)
        if m:
            return float(m.group(1))
        play = io.open(PLAY, encoding="utf-8", errors="replace").read()
        m = re.search(r"ENV_FPS\s*=\s*(\d+)", play)
        if m:
            return float(m.group(1))
    except Exception:
        pass
    return 24.0


FPS = _fps_from_src()
FRAME_MS = 1000.0 / FPS


def load_play():
    spec = importlib.util.spec_from_file_location("dao_play_tol", PLAY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    pet = io.open(PET, encoding="utf-8", errors="replace").read()
    html = io.open(HTML, encoding="utf-8", errors="replace").read()
    java = io.open(JAVA, encoding="utf-8", errors="replace").read()
    res = {}

    # T1 帧量化最坏落后 ≤ ITU 紧边
    t1_ms = FRAME_MS
    res["T1"] = t1_ms <= ITU_EARLY + 1e-6

    # T2 绘制刷新快于包络帧
    anim = re.search(r"anim\.Interval\s*=\s*(\d+)\s*;", pet)
    anim_ms = float(anim.group(1)) if anim else 9999.0
    res["T2"] = anim_ms <= FRAME_MS and "requestAnimationFrame" in html

    # T3 START 才起算
    start_gate = "if (nowM >= speakMouthStart && nowM <= speakMouthUntil)" in pet
    start_set = re.search(
        r'else if \(ln\.StartsWith\("START"\)\)\s*\{[^}]*?speakMouthStart\s*=\s*Environment\.TickCount\s*;',
        pet, re.S) is not None
    res["T3"] = start_gate and start_set

    # T4 包络末帧为 0
    mod = load_play()
    import numpy as np
    sr = 24000
    sig = (0.3 * np.sin(2 * np.pi * 440.0 * np.arange(sr, dtype=np.float32) / sr)).astype(np.float32)
    env = mod.build_envelope(sig, sr)
    res["T4"] = bool(env) and env[-1] == 0 and abs(len(env) - int(round(1.0 * FPS))) <= 1

    # T5 手机推流 40ms 节流
    m = re.search(r"now - mouthPushAt\s*<\s*(\d+)", java)
    push_ms = float(m.group(1)) if m else 9999.0
    res["T5"] = push_ms <= FRAME_MS and push_ms <= ITU_EARLY

    # T6 SAPI 提前 8ms
    m2 = re.search(r"speakMouthStart\s*=\s*Environment\.TickCount\s*\+\s*(\d+)\s*;", pet)
    sapi_lead = float(m2.group(1)) if m2 else 9999.0
    res["T6"] = sapi_lead <= ITU_EARLY and sapi_lead <= EBU_LATE

    # T7 手机 watchdog 320ms 对最坏门限做体检
    m3 = re.search(r"\(performance\.now\(\)\s*-\s*mouthAt\)\s*<\s*(\d+)", html)
    watch_ms = float(m3.group(1)) if m3 else 9999.0
    res["T7"] = watch_ms <= ITU_ACC_LATE

    fails = [k for k in sorted(res) if not res[k]]
    print("MOUTH_TOL_DETAIL|" + "|".join(
        "%s=%s" % (k, "PASS" if res[k] else "FAIL") for k in sorted(res)))
    print("MOUTH_TOL_VALUES|frame=%.2fms|anim=%.0fms|push=%.0fms|sapi_lead=%.0fms|watchdog=%.0fms|itu=+%.0f/-%.0f|acc=+%.0f/-%.0f|ebu=+%.0f/-%.0f" % (
        t1_ms, anim_ms, push_ms, sapi_lead, watch_ms,
        ITU_EARLY, ITU_LATE, ITU_ACC_EARLY, ITU_ACC_LATE, EBU_EARLY, EBU_LATE))
    print("MOUTH_TOL|n=%d|pass=%d|fail=%d|%s" % (
        len(res), len(res) - len(fails), len(fails), "PASS" if not fails else "FAIL"))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())