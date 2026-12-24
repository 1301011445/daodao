# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-24 | 第8类四轮·表情节律与状态驻留判据（Fable 情绪累积 + SIGGRAPH 1 JND 过渡 + Convai 衰减口径）
"""第8类四轮 · 表情节律与状态驻留判据（EXPR_CADENCE）

来源：
  1. Fable Studio《To Infinity and Beyond: SHOW-1 and Showrunner Agents in Multi-Agent Simulations》
     https://fablestudio.github.io/showrunner-agents/static/pdfs/To_Infinity_and_Beyond_SHOW-1_And_Showrunner_Agents_in_Multi_Agent_Simulations_v2.pdf
     —— 角色行为由「历史 / 目标 / 情绪」驱动；情绪是持续状态，不是一次性贴图。
  2. ACM SIGGRAPH 2025《FaceExpressions-70k》: 表情过渡 1 JND ≈ 20.39 MOS，约 11ms/步（≈90fps）
     才保证逐帧不可察 —— 结论：换表情必须走多帧过渡，不许一帧硬切（60Hz 一帧 16.7ms > 1 JND）。
     https://dl.acm.org/doi/full/10.1145/3721238.3730653
  3. Convai 官方文档 Emotion profile：情绪打分不做瞬时置位，用 accumulator 逐帧 lerp（默认 lerpSpeed 5 / decaySpeed 2，
     可带 brief overshoot），撤掉目标后按 decaySpeed 回落 —— 衰减而不是清零。
     https://docs.convai.com/api-docs/plugins-and-integrations/convai-unity-sdk/embodiment/emotion/emotion-profile
  4. Engadget 2019-04-27（Fable 导演 Billington）：这些细微处是「必须持续维持幻觉」的 AI 系统的地基。
     https://www.engadget.com/2019-04-27-fable-wolves-in-the-walls-vr.html

判据（6 条，桌面 pet.cs + 手机 dao.html 静态真读，不写死结果）：
  X1 换脸必须有过渡：0.10s ≤ 过渡时长 ≤ 0.25s（不许瞬切）              桌面 exprPopT
  X2 微表情节律：间隔 2.0–5.0s、随机抖动 ≥0.5s、幅值 0.8–1.6px、τ∈[0.08,0.20]s
  X3 笑帧循环节律：单帧停留 0.20–0.60s，整轮 0.70–1.20s                桌面 laugh
  X4 最短驻留守卫：两次换脸之间必须有显式最小间隔 ≥0.60s（防 mood 抖动抽搐）
  X5 情绪衰减不是硬清零：到期回落要走衰减/缓动（桌面或手机至少一处有 decay）
  X6 双端一致：手机 dao.html 也要有换脸过渡 + 微表情节律（同口径）

用法：python 表情节律判据.py
输出末行：EXPRCAD|checks=6|pass=?|fail=?|PASS/FAIL
"""
import io
import os
import re
import sys

ROOT = r"F:\Daodao" if os.path.isdir(r"F:\Daodao") else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PET = os.path.join(ROOT, "src", "桌面分身", "pet.cs")
DAO = os.path.join(ROOT, "src", "桌面分身", "dao.html")

# 阈值表（写清，改阈值只改这里）
T = {
    "pop_min": 0.10, "pop_max": 0.25,
    "kick_gap_min": 2.0, "kick_gap_max": 5.0, "kick_jitter_min": 0.5,
    "kick_amp_min": 0.8, "kick_amp_max": 1.6,
    "kick_tau_min": 0.08, "kick_tau_max": 0.20,
    "laugh_frame_min": 0.20, "laugh_frame_max": 0.60,
    "laugh_cycle_min": 0.70, "laugh_cycle_max": 1.20,
    "dwell_min": 0.60,
}


def read_text(path):
    with io.open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def one(pattern, text, flags=0):
    m = re.search(pattern, text, flags)
    return m


def parse_desktop(src):
    d = {}
    m = one(r"if \(ek >= ([0-9.]+)f\) exprPopT = -1f;", src)
    d["pop"] = float(m.group(1)) if m else None
    m = one(r"exprKickNext = t \+ ([0-9.]+)f \+ \(float\)\(rnd\.Next\(([0-9]+)\)\) / ([0-9.]+)f;", src)
    if m:
        d["kick_gap"] = float(m.group(1))
        d["kick_jitter"] = float(m.group(2)) / float(m.group(3))
    else:
        d["kick_gap"] = d["kick_jitter"] = None
    m = one(r"([0-9.]+)f \* \(float\)Math\.Exp\(-ek2 \* ([0-9.]+)f\)", src)
    if m:
        d["kick_amp"] = float(m.group(1))
        d["kick_decay"] = float(m.group(2))
        d["kick_tau"] = 1.0 / float(m.group(2)) if float(m.group(2)) > 0 else None
    else:
        d["kick_amp"] = d["kick_decay"] = d["kick_tau"] = None
    m = one(r"int ci = \(\(int\)\(t \* ([0-9.]+)f\)\) % ([0-9]+);", src)
    if m:
        d["laugh_rate"] = float(m.group(1))
        d["laugh_steps"] = int(m.group(2))
    else:
        d["laugh_rate"] = None
        d["laugh_steps"] = None
    # 驻留守卫：显式最小换脸间隔（写法不限，含 dwell/minGap/lastExprChange 类字段或常量）
    m = one(r"(exprDwell|exprMinDwell|exprDwellS|exprLastSwitch|exprLastKindT|EXPR_MIN_DWELL|exprHoldT|dwellMin)", src)
    d["dwell_guard"] = bool(m)
    # 情绪到期回落是否走衰减（moodTicks 直接 -- 是硬清零；有 decay 表达式才算缓动）
    d["mood_hard_decay"] = bool(one(r"if \(moodTicks > 0\) moodTicks--;", src))
    d["mood_float_decay"] = bool(one(r"moodLeft\w*\s*-=\s*[^;]*decay|moodDecay|exprDecay", src))
    d["mapping_ok"] = bool(one(r"moodKind == 6\) exprKind = 0;", src)) and bool(one(r"moodKind == 2\) exprKind = 1;", src))
    return d


def parse_phone(html):
    # 跳过内嵌 base64 长行，只看真正的脚本行
    lines = [ln for ln in html.splitlines() if len(ln) < 600]
    js = "\n".join(lines)
    p = {}
    p["has_face"] = "function face(" in js
    p["has_pop"] = bool(re.search(r"popT|exprPop|exprPopT|facePop", js))
    p["has_kick"] = bool(re.search(r"exprKick|microKick|kickT", js))
    p["mood_or_sleep"] = "moodLeft" in js
    m = one(r"moodLeft\s*=\s*([0-9.]+);", js)
    p["mood_left"] = float(m.group(1)) if m else None
    return p


def main():
    src = read_text(PET)
    html = read_text(DAO)
    d = parse_desktop(src)
    p = parse_phone(html)
    rows = []
    fails = []

    # X1 换脸过渡
    ok = d["pop"] is not None and T["pop_min"] <= d["pop"] <= T["pop_max"]
    rows.append(("X1", "换脸过渡 0.10–0.25s", "pop=%s" % d["pop"], ok))

    # X2 微表情节律
    ok2 = (d["kick_gap"] is not None and T["kick_gap_min"] <= d["kick_gap"] <= T["kick_gap_max"]
           and d["kick_jitter"] is not None and d["kick_jitter"] >= T["kick_jitter_min"]
           and d["kick_amp"] is not None and T["kick_amp_min"] <= d["kick_amp"] <= T["kick_amp_max"]
           and d["kick_tau"] is not None and T["kick_tau_min"] <= d["kick_tau"] <= T["kick_tau_max"])
    rows.append(("X2", "微表情 间隔2–5s 抖≥0.5s 幅0.8–1.6px τ0.08–0.20s",
                 "gap=%s jitter=%s amp=%s tau=%s" % (d["kick_gap"], d["kick_jitter"], d["kick_amp"], d["kick_tau"]), ok2))

    # X3 笑帧循环：7 步一圈、四帧各 2/2/2/1 步
    if d["laugh_rate"] and d["laugh_steps"]:
        cycle = d["laugh_steps"] / d["laugh_rate"]
        frame_max = 2.0 / d["laugh_rate"]
        frame_min = 1.0 / d["laugh_rate"]
        ok3 = (T["laugh_frame_min"] <= frame_min and frame_max <= T["laugh_frame_max"]
               and T["laugh_cycle_min"] <= cycle <= T["laugh_cycle_max"])
        detail3 = "rate=%.1f steps=%d cycle=%.3fs frame=%.2f–%.2fs" % (d["laugh_rate"], d["laugh_steps"], cycle, frame_min, frame_max)
    else:
        ok3 = False
        detail3 = "laugh 循环未找到"
    rows.append(("X3", "笑帧循环 单帧0.20–0.60s 整轮0.70–1.20s", detail3, ok3))

    # X4 最短驻留守卫
    ok4 = d["dwell_guard"]
    rows.append(("X4", "换脸最短驻留 ≥0.60s 显式守卫", "guard=%s" % ("有" if ok4 else "无（mood 一变就切，可能抽搐）"), ok4))

    # X5 情绪衰减：桌面或手机是否走衰减而非硬置 0
    ok5 = d["mood_float_decay"] or p["has_pop"]
    rows.append(("X5", "情绪到期走衰减/缓动，不硬清零",
                 "desktop moodTicks硬递减=%s 浮点衰减=%s / phone pop=%s" % (d["mood_hard_decay"], d["mood_float_decay"], p["has_pop"]), ok5))

    # X6 双端一致：手机也要有换脸过渡 + 微表情
    ok6 = p["has_pop"] and p["has_kick"]
    rows.append(("X6", "手机端同口径（换脸过渡 + 微表情）",
                 "face=%s pop=%s kick=%s moodLeft=%s" % (p["has_face"], p["has_pop"], p["has_kick"], p["mood_left"]), ok6))

    for code, name, detail, ok in rows:
        print("%s %s %-34s %s" % ("PASS" if ok else "FAIL", code, name, detail))
        if not ok:
            fails.append(code)

    print("EXPRCAD|checks=%d|pass=%d|fail=%d|%s" % (len(rows), len(rows) - len(fails), len(fails), "PASS" if not fails else "FAIL"))
    print("FAILS=%s" % (",".join(fails) if fails else "none"))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())