# -*- coding: utf-8 -*-
"""口型帧率判据（2026-12-18 第35类七轮）
把 24fps / 30fps / 48fps 三档放进同一张账：既看同步容差，也看与 60Hz 屏幕的整除性。
来源：ITU-R BT.1359-1、EBU R37 (+40/-60ms)、ATSC IS/191、MDN requestAnimationFrame(60Hz)。
判据：
F1 当前 24fps 帧长 41.67ms，满足 ITU 可察觉 +45ms（余量≥0）
F2 当前 24fps 帧长 ≤ EBU R37 +40ms（不满足则 FAIL）
F3 当前 24fps 与 60Hz 显示刷新率整除（60/24=2.5 非整数 → FAIL，存在 2/3 帧交替抖动）
F4 30fps：33.33ms ≤40ms 且 60/30=2 整数 → PASS（推荐档）
F5 48fps：20.83ms ≤40ms 但 60/48=1.25 非整数 → FAIL（不解决 60Hz cadence 抖动）
F6 手机端推流节流 40ms 是否 ≤ 1000/30≈33.3ms（升 30fps 时需同步收紧）
"""
import math
import os
import re
import sys

ROOT = r"F:\Daodao"
JAVA = os.path.join(ROOT, "src", "_apk", "src", "com", "daodao", "pet", "DaoBridge.java")
PET = os.path.join(ROOT, "src", "桌面分身", "pet.cs")
PLAY = os.path.join(ROOT, "play_audio.py")
REFRESH = 60.0  # MDN: 最常见 60Hz


def main():
    r = []

    def chk(name, ok, detail):
        r.append((name, bool(ok), detail))

    fps24 = 24.0
    t24 = 1000.0 / fps24
    chk("F1_24_itu45", t24 <= 45.0, "frame=%.2fms<=45 margin=%.2fms" % (t24, 45.0 - t24))
    chk("F2_24_ebu40", t24 <= 40.0, "frame=%.2fms<=40 delta=%.2fms" % (t24, 40.0 - t24))

    ratio24 = REFRESH / fps24
    chk("F3_24_60hz_div", abs(ratio24 - round(ratio24)) < 1e-9,
        "60/24=%.2f %s" % (ratio24, "整数" if abs(ratio24 - round(ratio24)) < 1e-9 else "非整数(2/3帧交替)"))

    t30 = 1000.0 / 30.0
    ratio30 = REFRESH / 30.0
    chk("F4_30_best", t30 <= 40.0 and abs(ratio30 - round(ratio30)) < 1e-9,
        "frame=%.2fms 60/30=%.1f" % (t30, ratio30))

    t48 = 1000.0 / 48.0
    ratio48 = REFRESH / 48.0
    chk("F5_48_misaligned", abs(ratio48 - round(ratio48)) < 1e-9,
        "frame=%.2fms 60/48=%.2f" % (t48, ratio48))

    java = open(JAVA, encoding="utf-8", errors="ignore").read()
    m = re.search(r"now\s*-\s*mouthPushAt\s*<\s*(\d+)", java)
    push = int(m.group(1)) if m else -1
    chk("F6_push_for_30fps", 0 < push <= (1000.0 / 30.0) + 0.01, "push=%dms <=33.3ms" % push)

    # 附带核对源码的 24fps 硬编码是否与 24 档一致（只作信息，不计分）
    pet = open(PET, encoding="utf-8", errors="ignore").read()
    play = open(PLAY, encoding="utf-8", errors="ignore").read()
    info_fps = ("pet24=%s" % ("* 24 / 1000" in pet)) + ("/rate24=%s" % ("rate / 24" in pet)) + \
               ("/play24=%s" % ("fps=24" in play))

    passed = sum(1 for _, ok, _ in r if ok)
    for name, ok, d in r:
        print("%s %s %s" % ("PASS" if ok else "FAIL", name, d))
    print("LIPSYNC_FPS|n=%d|pass=%d|fail=%d|%s|%s" % (
        len(r), passed, len(r) - passed, "PASS" if passed == len(r) else "FAIL", info_fps))
    return 0 if passed == len(r) else 1


if __name__ == "__main__":
    sys.exit(main())