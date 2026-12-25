# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-25 第8类五轮：表情状态驻留的时序预算（只读 pet.cs / dao.html，不改 exe/apk）
"""表情驻留预算判据 D1-D6（静态读参数 + 合成样本自检）

依据（来源 5 条，见 乐谱学习_第8类五轮_表情驻留时序预算.md）：
  A. Animation Mentor《Facial Animation 101》：情绪不是瞬间切换（emotions don't change on a dime），
     需要 emotional hang time，经中性/过渡脸再进入下一表情。
  B. Sage Journals 2026《Recognition patterns of dynamic emotional facial expression stimuli》：
     动态表情速度取 250/500/750/1000 ms 四档，识别准确率与强度、速度组合有关；500 ms 是中间档。
  C. arXiv:2312.03590《Revisiting Micro and Macro Expressions in Computer Graphics Characters》：
     100 ms micro expression + 510 ms macro expression，前后各接 300 ms neutral——macro 驻留约 0.51s。
  D. AWN《Advanced Art of Stop-Motion Animation: Character Animation - Part 1》：
     hold 最多 2–3 秒，超过要用眨眼/次级微动打断（moving hold）。
  E. Animation Mentor《Why All Animators Need to Master the Moving Hold》：
     moving hold = 用极小的过冲/次级运动撑住长 key pose，不让人物看起来死掉。

判据（30fps，1 帧 = 33.33ms）：
  D1 换脸 onset：exprPop 落定 0.18–0.40s（风格化桌宠缩短版；500ms 只作人类写实上界参考）
  D2 状态驻留：mood 最短驻留守卫 >= 0.50s（macro 510ms / 12帧@24fps），且统一 SetMood 入口
  D3 到期 offset：有 0.25–0.60s 淡出（offset 应比 onset 长，但桌宠响应不超过 0.6s）
  D4 moving hold：微动间隔 1.0–3.0s、幅值 0.8–2.0px
  D5 表情帧最短驻留：笑帧/表情循环最短停留 >= 0.20s（6帧@30fps，绝对下限）
  D6 手机端同节律：dao.html 同时有淡出 token 与微动 token
自检：--selftest 用正/负合成样本证明六条不是恒 PASS / 恒 FAIL。

用法：python -X utf8 表情驻留预算判据.py [--selftest]
输出末行：EXPRBUDGET|checks=6|pass=X|fail=Y|PASS/FAIL
"""
import io
import os
import re
import sys

ROOT = (r"F:\Daodao" if (os.name == "nt" and os.path.isdir(r"F:\Daodao"))
        else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
PET = os.path.join(ROOT, "src", "桌面分身", "pet.cs")
HTML = os.path.join(ROOT, "src", "_apk", "assets", "dao.html")

T = {
    "onset_min": 0.18, "onset_max": 0.40,
    "dwell_min": 0.50,          # macro 驻留 510ms，按 0.50s 取整
    "fade_min": 0.25, "fade_max": 0.60,
    "kick_min": 1.0, "kick_max": 3.0,
    "amp_min": 0.8, "amp_max": 2.0,
    "frame_hold_min": 0.20,
    "fps": 30.0,
}


def rd(p):
    return io.open(p, encoding="utf-8", errors="replace").read()


def strip_cs_comments(src):
    src = re.sub(r"/\*.*?\*/", " ", src, flags=re.S)
    out = []
    for ln in src.splitlines():
        i = ln.find("//")
        if i >= 0:
            ln = ln[:i]
        out.append(ln)
    return "\n".join(out)


def strip_html_comments(src):
    src = re.sub(r"<!--.*?-->", " ", src, flags=re.S)
    out = []
    for ln in src.splitlines():
        i = ln.find("//")
        if i >= 0:
            ln = ln[:i]
        out.append(ln)
    return "\n".join(out)


def _parse_onset(pet):
    m = re.search(r"if\s*\(\s*ek\s*>=\s*([0-9.]+)f\s*\)\s*exprPopT\s*=\s*-1f", pet)
    if m:
        return float(m.group(1))
    return 0.0


def _parse_dwell(pet):
    has_setter = bool(re.search(r"\bSetMood\s*\(", pet))
    guard = 0.0
    for name in ("moodMinHold", "moodDwell", "moodLock", "dwellGuard", "exprMinDwell"):
        m = re.search(name + r"\s*=\s*([0-9.]+)f", pet)
        if m:
            guard = max(guard, float(m.group(1)))
    # 也接受“if (moodTicks > 15) return;”这类 15 帧守卫（30fps=0.50s）
    if not guard and has_setter:
        m = re.search(r"if\s*\(\s*moodTicks\s*>\s*(\d+)\s*\)\s*return\s*;", pet)
        if m:
            guard = int(m.group(1)) / T["fps"]
    writes = len(re.findall(r"(?:\bme\.)?\bmoodKind\s*=\s*[^=]", pet))
    return guard, has_setter, writes


def _parse_fade(pet):
    val = 0.0
    for name in ("exprFadeDur", "moodFadeDur", "exprFadeSec", "moodFadeSec", "exprFade", "moodFade"):
        m = re.search(name + r"\s*=\s*([0-9.]+)f", pet)
        if m:
            val = max(val, float(m.group(1)))
    has_token = bool(re.search(r"exprFade|moodFade|exprBlend|moodBlend", pet))
    has_dec = bool(re.search(r"if\s*\(\s*moodTicks\s*>\s*0\s*\)\s*moodTicks--", pet))
    return val, has_token, has_dec


def _parse_kick(pet):
    base = re.search(r"exprKickNext\s*=\s*t\s*\+\s*([0-9.]+)f\s*\+", pet)
    span = re.search(r"exprKickNext\s*=\s*t\s*\+\s*[0-9.]+f\s*\+\s*\(float\)\(rnd\.Next\((\d+)\)\)\s*/\s*1000f", pet)
    amp = re.search(r"exprKickAmp\s*=\s*([0-9.]+)f\s*\*", pet)
    lo = float(base.group(1)) if base else None
    hi = (lo + int(span.group(1)) / 1000.0) if (base and span) else None
    a = float(amp.group(1)) if amp else None
    return lo, hi, a


def _parse_smile_frame(pet):
    m = re.search(r"\(int\)\(t\s*\*\s*([0-9.]+)f\)\)\s*%\s*(\d+)", pet)
    if not m:
        return 0.0, 0.0, []
    hz, mod = float(m.group(1)), int(m.group(2))
    exprs = [m.group(1) for m in re.finditer(r"int\s+li\s*=\s*([^;]+);", pet)]
    th = []
    for e in exprs:
        found = sorted(set(int(x) for x in re.findall(r"ci\s*<\s*(\d+)", e)))
        if len(found) > len(th):
            th = found
    if not th:
        return hz, mod, []
    bounds = [0] + th + [mod]
    steps = [bounds[i + 1] - bounds[i] for i in range(len(bounds) - 1) if bounds[i + 1] > bounds[i]]
    if not steps or hz <= 0:
        return hz, mod, steps
    return hz, mod, steps


def judge(pet_src, html_src):
    pet = strip_cs_comments(pet_src)
    html = strip_html_comments(html_src)
    rows = []

    def chk(name, ok, detail):
        rows.append((name, bool(ok), detail))

    onset = _parse_onset(pet)
    chk("D1 换脸 onset 0.18-0.40s", T["onset_min"] <= onset <= T["onset_max"],
        "onset=%.3fs threshold=%.2f-%.2fs" % (onset, T["onset_min"], T["onset_max"]))

    dwell, setter, writes = _parse_dwell(pet)
    d2_ok = dwell >= T["dwell_min"] and setter
    chk("D2 状态驻留 >=0.50s 且有统一 SetMood 守卫", d2_ok,
        "guard=%.2fs setter=%s direct_moodKind_assign=%d" % (dwell, setter, writes))

    fade, has_fade, has_dec = _parse_fade(pet)
    d3_ok = has_fade and has_dec and T["fade_min"] <= fade <= T["fade_max"]
    chk("D3 到期软收尾 0.25-0.60s", d3_ok,
        "fade=%.3fs token=%s dec=%s" % (fade, has_fade, has_dec))

    lo, hi, amp = _parse_kick(pet)
    d4_ok = (lo is not None and hi is not None and amp is not None
             and lo >= T["kick_min"] and hi <= T["kick_max"]
             and T["amp_min"] <= amp <= T["amp_max"])
    chk("D4 moving hold 1.0-3.0s / 0.8-2.0px", d4_ok,
        "gap=%s amp=%s" % (("%.2f-%.2fs" % (lo, hi)) if (lo is not None and hi is not None) else "NA",
                           ("%.2fpx" % amp) if amp is not None else "NA"))

    hz, mod, steps = _parse_smile_frame(pet)
    min_hold = (min(steps) / hz) if (steps and hz > 0) else 0.0
    d5_ok = min_hold >= T["frame_hold_min"]
    chk("D5 表情帧最短驻留 >=0.20s", d5_ok,
        "hz=%s mod=%s steps=%s min_hold=%.3fs" % (hz or "NA", mod or "NA", steps or "NA", min_hold))

    d6_fade = bool(re.search(r"moodFade|exprFade|moodBlend|faceFade", html)) if html else False
    d6_kick = bool(re.search(r"moodKick|exprKick|movingHold|microMove", html)) if html else False
    chk("D6 手机端同节律（淡出+微动）", d6_fade and d6_kick,
        "html=%d fade=%s kick=%s" % (len(html), d6_fade, d6_kick))

    npass = sum(1 for _, ok, _ in rows if ok)
    nfail = len(rows) - npass
    return rows, npass, nfail


def selftest():
    good_pet = r'''
    float exprPopT=-1f; int moodKind=0; float moodMinHold=0.50f; float exprFadeDur=0.30f;
    void SetMood(int k){ if (moodTicks > 15) return; moodKind = k; }
    if (ek >= 0.20f) exprPopT = -1f;
    exprKickNext = t + 2.4f + (float)(rnd.Next(600)) / 1000f;
    if (exprKickT >= 0f) { float ek2 = t - exprKickT; if (ek2 >= 0f && ek2 < 1.0f) exprKickAmp = 1.2f * (float)Math.Exp(-ek2 * 8f); }
    ci = ((int)(t * 8.0f)) % 8;
    int li = ci < 2 ? 0 : (ci < 4 ? 1 : (ci < 6 ? 2 : 3));
    if (moodTicks > 0) moodTicks--;
    '''
    good_html = "var moodFade=0.3; var moodKick=2.4;"
    rows, p, f = judge(good_pet, good_html)
    bad_rows, bp, bf = judge("int moodKind = 0; moodTicks--;", "")
    ok = (p == 6 and f == 0 and bp == 0 and bf == 6)
    for name, ok1, detail in rows:
        print("%s [good] %s | %s" % ("PASS" if ok1 else "FAIL", name, detail))
    print("SELFTEST|good=%d/6|bad=%d/6|%s" % (p, bp, "PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main():
    if "--selftest" in sys.argv:
        return selftest()
    if not os.path.isfile(PET):
        print("EXPRBUDGET|checks=6|pass=0|fail=6|FAIL|pet.cs missing")
        return 1
    pet_src = rd(PET)
    html_src = rd(HTML) if os.path.isfile(HTML) else ""
    rows, npass, nfail = judge(pet_src, html_src)
    for name, ok, detail in rows:
        print("%s %s | %s" % ("PASS" if ok else "FAIL", name, detail))
    print("EXPRBUDGET|checks=%d|pass=%d|fail=%d|%s" % (len(rows), npass, nfail, "PASS" if nfail == 0 else "FAIL"))
    return 0 if nfail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())