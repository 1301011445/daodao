# -*- coding: utf-8 -*-
"""手机端标点分级停顿判据（第6类六轮 · 2026-12-08）
判的是「手机端那张表跟桌面是不是同一张、有没有真把停顿插进队列」，
数据从两份源码里读，不读注释、不读计划值。

用法：python -X utf8 手机停顿表判据.py
末行：MOBILEPAUSE|checks=N|pass=N|fail=N|PASS/FAIL
"""
import io, os, re, sys, json

JAVA = r"F:\Daodao\src\_apk\src\com\daodao\pet\DaoBridge.java"
PY = r"F:\Daodao\tools\语音\分句停顿.py"

def read(p):
    with io.open(p, "r", encoding="utf-8", errors="replace") as f:
        return f.read()

def main():
    if not (os.path.exists(JAVA) and os.path.exists(PY)):
        print("MOBILEPAUSE|checks=0|pass=0|fail=1|FAIL")
        print("缺文件：%s / %s" % (JAVA, PY))
        return 1
    js, ps = read(JAVA), read(PY)
    checks, detail = [], []

    # 1) 桌面表
    m = re.search(r"GAP_MS\s*=\s*\{([^}]*)\}", ps)
    py_gaps = {}
    if m:
        for k, v in re.findall(r"\"(\w+)\"\s*:\s*([0-9.]+)", m.group(1)):
            py_gaps[k] = float(v)

    # 2) 手机表
    m2 = re.search(r"PAUSE_GAP_MS\s*=\s*\{([^}]*)\}", js)
    j_gaps = []
    if m2:
        j_gaps = [float(x) for x in re.findall(r"[0-9.]+", m2.group(1))][:5]
    m3 = re.search(r"PAUSE_GAP_NONE\s*=\s*([0-9]+)", js)
    j_none = float(m3.group(1)) if m3 else -1.0

    order = ["enum", "comma", "semi", "period", "quest"]
    diffs = []
    for i, k in enumerate(order):
        if i < len(j_gaps) and k in py_gaps:
            diffs.append(abs(j_gaps[i] - py_gaps[k]))

    # M1 五档同值
    ok1 = len(diffs) == 5 and max(diffs) <= 3.0
    checks.append(("M1-五档同值", ok1, "档位差 %s ms" % (["%.0f" % d for d in diffs] if diffs else "缺表")))

    # M2 单调（顿<逗<分<句），问号落在逗与句之间
    ok2 = False
    if len(j_gaps) == 5:
        ok2 = j_gaps[0] < j_gaps[1] < j_gaps[2] < j_gaps[3] and j_gaps[1] <= j_gaps[4] <= j_gaps[3]
    checks.append(("M2-单调", ok2, ("顿%.0f<逗%.0f<分%.0f<句%.0f，问%.0f" % tuple(j_gaps)) if len(j_gaps) == 5 else "表不全"))

    # M3 单档落在 60~550 ms
    ok3 = len(j_gaps) == 5 and all(60 <= g <= 550 for g in j_gaps)
    checks.append(("M3-档位范围60~550", ok3, "min%.0f max%.0f" % (min(j_gaps), max(j_gaps)) if j_gaps else "缺表"))

    # M4 兜底档夹在逗号与分号之间
    ok4 = (len(j_gaps) == 5) and (j_gaps[1] <= j_none <= j_gaps[2])
    checks.append(("M4-兜底档", ok4, "none=%.0f" % j_none))

    # M5 speak() 真把停顿插进队列
    ok5 = ("playSilentUtterance" in js) and ("splitSentences" in js) and ("QUEUE_ADD" in js)
    checks.append(("M5-静音插队", ok5, "playSilentUtterance=%s splitSentences=%s" %
                   ("playSilentUtterance" in js, "splitSentences" in js)))

    # M6 句间也补了停顿（Edge 逐句合成那条链）
    ok6 = bool(re.search(r"sayOne\(t,\s*gen\);[\s\S]{0,400}gapForText\(t\)", js)) and \
          bool(re.search(r"gapForText\(t\);[\s\S]{0,160}Thread\.sleep", js))
    checks.append(("M6-句间补停顿", ok6, "sayPump 有 gapForText+Thread.sleep"))

    # M7 标点→档映射覆盖六种写法
    want = {}
    if len(j_gaps) == 5:
        want = {"、": j_gaps[0], "，": j_gaps[1], "；": j_gaps[2], "。": j_gaps[3], "？": j_gaps[4]}
    missed = [c for c in want if ("'%s'" % c) not in js]
    ok7 = (len(missed) == 0) and len(j_gaps) == 5
    checks.append(("M7-六标点覆盖", ok7, "缺 %s" % (missed if missed else "无")))

    for name, ok, msg in checks:
        print(("PASS  " if ok else "FAIL  ") + name + " | " + msg)
    p = sum(1 for _, ok, _ in checks if ok)
    f = len(checks) - p
    print("MOBILEPAUSE|checks=%d|pass=%d|fail=%d|%s" % (len(checks), p, f, "PASS" if f == 0 else "FAIL"))
    return 0 if f == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
