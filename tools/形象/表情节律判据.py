# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-24 第8类四轮：表情节律与状态驻留（本地真跑；只读源码不改 pet.cs/exe/apk）
"""表情节律判据 X1-X7（读源码静态判，阈值集中在 T）

依据（来源 3 条，见 乐谱学习_第8类四轮_表情节律与状态驻留.md）：
  A. arXiv:1910.08685《Real-Time Lip Sync for Live 2D Animation》：animators never show a given viseme
     for less than two frames；先滤 1 帧噪声再降采样。
  B. Animation World Network《The Advanced Art of Stop-Motion Animation: Character Animation - Part 1》：
     24fps 下 6 帧才「感觉到」、8 帧才「看见」、12 帧才吃进脑子；一个 hold 最多 2-3 秒，
     超过就要用眨眼/次级微动打断（moving hold）。
  C. Brian Lemay《Lip Sync and Character Animation - Timing》：2-5 帧不算 hold，6 帧是绝对下限；
     12 帧（0.5s）够一个表情被读出，16-18 帧更好，24 帧以上太长（除喜剧）。
  D. Fable Studio SHOW-1 / Showrunner Agents（fablestudio.github.io）：角色状态含 emotional states，
     持续演化而不是一次性硬切。

判据（帧率按 30fps，1 帧 = 33.33ms）：
  X1 换脸过渡：有 exprPop 类 0.10-0.30s 的落定/回弹时长（30fps 下 3-9 帧）
  X2 持续期微动：表情持续期间有 1.0-3.0s 内的头部微动计划，幅值 0.8-2.0px
  X3 最短帧驻留：笑帧/表情动态帧最短停留 >= 0.20s（6 帧@30fps，C 的绝对下限）
  X4 状态最短驻留守卫：moodKind 被覆盖前有最短驻留判断（防 0.1s 内被别的指令掀掉）
  X5 到期软收尾：moodTicks 归零时走过渡/衰减（exprFade/lerp），不硬切回平常脸
  X6 手机端同节律：dao.html 也有换脸过渡与微动（不是桌面端独有）
  X7 驻留不超上限：微动间隔上限 <= 3.0s（B：hold 最多 2-3 秒要被打断）

用法：python -X utf8 表情节律判据.py
输出末行：EXPRCAD|checks=7|pass=X|fail=Y|PASS/FAIL
"""
import io
import os
import re
import sys

ROOT = (r"F:\Daodao" if (os.name == "nt" and os.path.isdir(r"F:\Daodao"))
        else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
PET = os.path.join(ROOT, "src", "桌面分身", "pet.cs")
HTML = os.path.join(ROOT, "src", "_apk", "assets", "dao.html")

# 阈值集中（改这里就是改口径；来源见文件头）
T = {
    "pop_min": 0.10, "pop_max": 0.30,       # X1 换脸落定秒
    "kick_min": 1.0, "kick_max": 3.0,       # X2 微动间隔下限/上限
    "kick_amp_min": 0.8, "kick_amp_max": 2.0,  # X2 微动幅值 px
    "min_frame_hold": 0.20,                  # X3 最短帧驻留秒（6 帧@30fps）
    "max_micro_gap": 3.0,                    # X7 微动最大间隔秒
    "fps": 30.0,
}


def rd(p):
    return io.open(p, encoding="utf-8", errors="replace").read()


def strip_comments_keep_code(src):
    # 只删 // 行注释，保留代码本体（避免注释里的数字把判据骗过）
    out = []
    for ln in src.splitlines():
        i = ln.find("//")
        if i >= 0:
            ln = ln[:i]
        out.append(ln)
    return "\n".join(out)


def num(pat, s, default=None, flags=re.S):
    m = re.search(pat, s, flags)
    if not m:
        return default
    try:
        return float(m.group(1))
    except Exception:
        return default


def main():
    if not os.path.isfile(PET):
        print("EXPRCAD|checks=7|pass=0|fail=7|FAIL|pet.cs missing")
        return 1
    pet = strip_comments_keep_code(rd(PET))
    html = strip_comments_keep_code(rd(HTML)) if os.path.isfile(HTML) else ""
    r = []

    def chk(name, ok, detail):
        r.append((name, bool(ok), detail))

    # X1 换脸过渡：exprPopT 从 -1 起步，按下式衰减，>=X 秒收尾
    pop = num(r"if\s*\(\s*ek\s*>=\s*([0-9.]+)f\s*\)\s*exprPopT\s*=\s*-1f", pet)
    pop_ok = pop is not None and T["pop_min"] <= pop <= T["pop_max"]
    chk("X1 换脸过渡 0.10-0.30s", pop_ok, "pop=%s" % ("NA" if pop is None else "%.2fs" % pop))

    # X2 持续期微动：exprKickNext = t + base + rnd.Next(span)/1000
    base = num(r"exprKickNext\s*=\s*t\s*\+\s*([0-9.]+)f\s*\+", pet)
    span_ms = num(r"exprKickNext\s*=\s*t\s*\+\s*[0-9.]+f\s*\+\s*\(float\)\(rnd\.Next\((\d+)\)\)", pet)
    amp = num(r"exprKickAmp\s*=\s*([0-9.]+)f\s*\*", pet)
    kmin = base
    kmax = (base + span_ms / 1000.0) if (base is not None and span_ms is not None) else None
    amp_ok = amp is not None and T["kick_amp_min"] <= amp <= T["kick_amp_max"]
    x2_ok = (kmin is not None and kmax is not None and kmin >= T["kick_min"]
             and kmax <= 4.5 and amp_ok)
    chk("X2 持续期微动 1.0s+ 倍率 0.8-2.0px", x2_ok,
        "gap=%.2f-%.2fs amp=%s" % (kmin or -1, kmax or -1, ("%.1fpx" % amp) if amp is not None else "NA"))

    # X3 最短帧驻留：笑帧节奏 steps/s + 分段模式（ci<2 / ci<4 / ci<6 / else 1 步）
    hz = num(r"\(int\)\(t\s*\*\s*([0-9.]+)f\)\)\s*%\s*7", pet)
    m = re.search(r"int\s+li\s*=\s*ci\s*<\s*2\s*\?\s*0\s*:\s*\(ci\s*<\s*4\s*\?\s*1\s*:\s*\(ci\s*<\s*6\s*\?\s*2\s*:\s*3\)\)", pet)
    steps_pat = [2, 2, 2, 1] if m else []
    if hz:
        min_hold = min(steps_pat) / hz if steps_pat else None
    else:
        min_hold = None
    x3_ok = min_hold is not None and min_hold >= T["min_frame_hold"]
    chk("X3 表情帧最短驻留 >= 0.20s", x3_ok,
        "hz=%s min_frame=%s" % (hz if hz else "NA",
                               ("%.3fs(%d帧@%dfps)" % (min_hold, round(min_hold * T["fps"]), int(T["fps"]))) if min_hold else "NA"))

    # X4 状态最短驻留守卫：moodKind 赋值前是否受 moodTicks 下限保护（moodMinHold 类变量或 if(moodTicks<...) 早退）
    guard = re.search(r"moodMinHold|moodDwell|moodLock|dwellGuard", pet)
    hard_overwrites = re.findall(r"moodKind\s*=\s*[^;]+;", pet)
    x4_ok = bool(guard)
    chk("X4 状态最短驻留守卫", x4_ok,
        "guard=%s moodKind赋值=%d 处无统一守卫" % (bool(guard), len(hard_overwrites)))

    # X5 到期软收尾：moodTicks 归零处是否有 fade/lerp（exprFade / moodFade / exprBlend）
    fade = re.search(r"exprFade|moodFade|exprBlend|moodBlend", pet)
    decrement = re.search(r"if\s*\(\s*moodTicks\s*>\s*0\s*\)\s*moodTicks--", pet)
    x5_ok = bool(fade) and bool(decrement)
    chk("X5 到期软收尾（衰减不硬切）", x5_ok,
        "dec=%s fade=%s" % (bool(decrement), bool(fade)))

    # X6 手机端同节律：dao.html 里有换脸过渡变量或微动计划
    h6 = re.search(r"moodFade|exprPop|moodKick|exprFade|moodPop", html) if html else None
    x6_ok = bool(h6)
    chk("X6 手机端同节律（过渡+微动）", x6_ok,
        "dao.html=%d B hit=%s" % (len(html), h6.group(0) if h6 else "无"))

    # X7 驻留不超上限：微动间隔上限 <= 3.0s
    x7_ok = kmax is not None and kmax <= T["max_micro_gap"]
    chk("X7 微动间隔上限 <= 3.0s（hold 2-3s 必被打断）", x7_ok,
        "gap_max=%s threshold=%.1fs" % (("%.2fs" % kmax) if kmax else "NA", T["max_micro_gap"]))

    npass = sum(1 for _, ok, _ in r if ok)
    nfail = len(r) - npass
    for name, ok, detail in r:
        print("%s %s | %s" % ("PASS" if ok else "FAIL", name, detail))
    print("EXPRCAD|checks=%d|pass=%d|fail=%d|%s" % (len(r), npass, nfail, "PASS" if nfail == 0 else "FAIL"))
    return 0 if nfail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())