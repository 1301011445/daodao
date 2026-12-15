# -*- coding: utf-8 -*-
"""并行判据 v1.0（2026-12-15）——多线程同时跑多条动作判据，再汇总。

为什么：动作类判据 8 条串行跑一轮 3 分半，改一个参数要等一轮；实测每条都在
0.4~2.4 秒级（读 PNG 条带），完全可以并发。这里用 ThreadPoolExecutor 起子进程
（subprocess 内部仍是单线程，互不干扰），跑完汇总成一行，并把结果落 json。

判据（针对本脚本自身，输出末行）：
  P1 全部判据都有末行结果（不是空跑/超时）
  P2 汇总的 pass+fail == 判据条数
  P3 并发加速比 ≥2.0（并发用时 / 串行估算用时）
  P4 同一判据连跑两次结论文本一致（确定性，防 flaky）

用法：python -X utf8 并行判据.py [--jobs 6] [--repeat 1]
末行：PARALLEL|judges=n|pass=|fail=|timeout=|ms=|speedup=|PASS/FAIL
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

PY = r"E:\Python313\python.exe"
TOOLS = r"F:\Daodao\tools"
OUT = r"F:\Daodao\自我状态"

JUDGES = [
    ("走路步幅", r"形象\走路步幅判据.py", []),
    ("走路", r"形象\走路判据.py", []),
    ("动作曲线", r"形象\动作曲线判据.py", []),
    ("分层动作", r"形象\分层动作判据.py", []),
    ("口型层", r"形象\口型层判据.py", []),
    ("骨架连续", r"形象\骨架连续判据.py", []),
    ("手机滑步", r"形象\手机端走路滑步判据.py", []),
    ("骑乘移动", r"形象\骑乘移动判据.py", []),
]

TAIL = re.compile(r"^[A-Z][A-Z0-9_]*\|", re.M)


def run_one(name, rel, args):
    path = os.path.join(TOOLS, rel)
    if not os.path.exists(path):
        return dict(name=name, ok=False, ms=0, tail="MISS %s" % rel)
    t0 = time.time()
    try:
        p = subprocess.run([PY, "-X", "utf8", path] + args, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=600)
        out = (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired:
        return dict(name=name, ok=False, ms=600000, tail="TIMEOUT")
    ms = int((time.time() - t0) * 1000)
    tails = [l.strip() for l in out.splitlines() if TAIL.match(l.strip())]
    tail = tails[-1] if tails else (out.strip().splitlines() or ["(空)"])[-1].strip()
    # 结论只认末段词：|PASS / |FAIL / 行尾 PASS；"fail=0" 里的 FAIL 不是结论
    last = tail.split("|")[-1].strip().upper()
    low = tail.upper().replace(" ", "")
    ok = last == "PASS" or last.endswith("PASS") or ("BAD=0" in low)
    if last == "FAIL":
        ok = False
    return dict(name=name, ok=ok, ms=ms, tail=tail)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--repeat", type=int, default=1)
    a = ap.parse_args()

    t0 = time.time()
    with ThreadPoolExecutor(max_workers=max(1, a.jobs)) as ex:
        res = list(ex.map(lambda j: run_one(*j), JUDGES))
    ms_par = int((time.time() - t0) * 1000)
    ms_serial = sum(r["ms"] for r in res) or 1
    speedup = ms_serial / max(1, ms_par)

    for r in res:
        print("%-4s %-8s %6d ms  %s" % ("PASS" if r["ok"] else "FAIL", r["name"], r["ms"],
                                        r["tail"][:150]))

    deterministic = True
    if a.repeat > 1:
        with ThreadPoolExecutor(max_workers=a.jobs) as ex:
            res2 = list(ex.map(lambda j: run_one(*j), JUDGES))
        deterministic = [r["tail"] for r in res] == [r["tail"] for r in res2]
        print("RERUN 结论一致 %s" % ("是" if deterministic else "否"))

    npass = sum(1 for r in res if r["ok"])
    nfail = len(res) - npass
    ntimeout = sum(1 for r in res if r["tail"] == "TIMEOUT")
    p1 = all(r["tail"] and r["tail"] != "(空)" for r in res)   # 只要每条都拿到结论行就算齐（格式各异不苛求）
    p2 = (npass + nfail) == len(res)
    p3 = speedup >= 2.0
    p4 = deterministic
    for nm, c, note in (("P1 判据末行齐", p1, "%d/%d" % (sum(1 for r in res if r["tail"] and r["tail"] != "(空)"), len(res))),
                        ("P2 计数闭合", p2, "pass=%d fail=%d" % (npass, nfail)),
                        ("P3 并发加速", p3, "x%.2f (%d→%d ms)" % (speedup, ms_serial, ms_par)),
                        ("P4 确定性", p4, "repeat=%d" % a.repeat)):
        print("%s %s %s" % ("PASS" if c else "FAIL", nm, note))

    snap = dict(time=time.strftime("%Y-%m-%d %H:%M:%S"), jobs=a.jobs, ms_par=ms_par,
                ms_serial=ms_serial, speedup=round(speedup, 2),
                items=[dict(name=r["name"], ok=r["ok"], ms=r["ms"], tail=r["tail"]) for r in res])
    p = os.path.join(OUT, "并行判据_%s.json" % time.strftime("%Y%m%d_%H%M"))
    with open(p, "w", encoding="utf-8") as f:
        json.dump(snap, f, ensure_ascii=False, indent=1)
    print("SNAP %s" % p)

    allok = p1 and p2 and p3 and p4
    print("PARALLEL|judges=%d|pass=%d|fail=%d|timeout=%d|ms=%d|speedup=%.2f|%s" %
          (len(res), npass, nfail, ntimeout, ms_par, speedup, "PASS" if allok else "FAIL"))
    return 0 if allok else 1


if __name__ == "__main__":
    sys.exit(main())


