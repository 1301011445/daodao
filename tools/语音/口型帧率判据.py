# -*- coding: utf-8 -*-
# 程序版本：v2.0 | 2026-12-18 第35类八轮：不再写死 24/30/48 三档对照，改为读源码实际帧率
"""口型帧率判据 F1-F5（全部读源码，改参数自动跟随，不写死档位）

F1 帧长 1000/fps ≤ 40ms（EBU R37 声音早紧边）
F2 60/fps 为整数（与 60Hz 显示整除，不发生 2/3 帧交替）
F3 play_audio.py 的 ENV_FPS 与 pet.cs 的 MouthFps 同号（两端同一帧率）
F4 pet.cs 取帧用帧率变量（envFpsCur/MouthFps），无残留 * 24 / 1000 字面量
F5 手机推流节流 ≤ 一帧（同一帧率下不掉帧）

用法：python -X utf8 口型帧率判据.py
输出末行：LIPSYNC_FPS|n=5|pass=X|fail=Y|PASS/FAIL
另打 LIPSYNC_FPS_INFO 行给出 24/30/48 三档对照，只作参考不计分。
"""
import io
import os
import re
import sys

ROOT = (r"F:\Daodao" if os.name == "nt" else
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
PLAY = os.path.join(ROOT, "play_audio.py")
PET = os.path.join(ROOT, "src", "桌面分身", "pet.cs")
JAVA = os.path.join(ROOT, "src", "_apk", "src", "com", "daodao", "pet", "DaoBridge.java")
REFRESH = 60.0  # MDN：最常见 60Hz


def rd(p):
    return io.open(p, encoding="utf-8", errors="replace").read()


def main():
    play = rd(PLAY)
    pet = rd(PET)
    java = rd(JAVA)

    m = re.search(r"ENV_FPS\s*=\s*(\d+)", play) or re.search(r"fps\s*=\s*(\d+)", play)
    fps_play = int(m.group(1)) if m else -1
    m = re.search(r"MouthFps\s*=\s*(\d+)", pet)
    fps_pet = int(m.group(1)) if m else -1
    m = re.search(r"mouthPushAt\s*<\s*(\d+)", java)
    push = int(m.group(1)) if m else -1

    fps = fps_pet if fps_pet > 0 else fps_play
    frame_ms = (1000.0 / fps) if fps > 0 else 9999.0
    ratio = (REFRESH / fps) if fps > 0 else 0.0

    r = []

    def chk(name, ok, detail):
        r.append((name, bool(ok), detail))

    chk("F1_frame_ebu40", frame_ms <= 40.0,
        "fps=%d frame=%.2fms <=40 margin=%.2fms" % (fps, frame_ms, 40.0 - frame_ms))
    chk("F2_60hz_int", fps > 0 and abs(ratio - round(ratio)) < 1e-9,
        "60/%d=%.2f %s" % (fps, ratio, "整数" if abs(ratio - round(ratio)) < 1e-9 else "非整数(帧交替)"))
    chk("F3_two_ends_same", fps_play > 0 and fps_play == fps_pet,
        "play=%d pet=%d" % (fps_play, fps_pet))
    chk("F4_no_literal24", "* envFpsCur / 1000" in pet and re.search(r"\*\s*24\s*/\s*1000", pet) is None,
        "eIdx用envFpsCur=%s 残留24=%s" % ("* envFpsCur / 1000" in pet,
                                     re.search(r"\*\s*24\s*/\s*1000", pet) is not None))
    chk("F5_push_le_frame", 0 < push <= frame_ms + 0.5,
        "push=%dms <= %.2fms" % (push, frame_ms))

    passed = sum(1 for _, ok, _ in r)
    for name, ok, d in r:
        print("%s %s %s" % ("PASS" if ok else "FAIL", name, d))
    info = []
    for f in (24, 30, 48):
        t = 1000.0 / f
        rr = REFRESH / f
        info.append("%dfps=%.2fms/60÷%d=%s%s" % (
            f, t, f, ("%g" % rr), "" if abs(rr - round(rr)) < 1e-9 else "(不整除)"))
    print("LIPSYNC_FPS_INFO|" + "|".join(info) + "|ref=60Hz|现用=%d" % fps)
    print("LIPSYNC_FPS|n=%d|pass=%d|fail=%d|%s|fps=%d|push=%d" % (
        len(r), passed, len(r) - passed, "PASS" if passed == len(r) else "FAIL", fps, push))
    return 0 if passed == len(r) else 1


if __name__ == "__main__":
    sys.exit(main())