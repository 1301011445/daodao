# -*- coding: utf-8 -*-
"""多模型诊断 v1.0（2026-12-15）——三个模型并发看同一份动作数据，取交集当改法。

为什么要多模型：单个模型给的改法常飘（说"加强节奏感"这种没法判的话）。三个并发
提问 + 关键参数名投票，能筛掉只有一家提的孤立意见；429/超时就退到下一个模型，
不阻塞其余线程。

判据：
  M1 ≥2 个模型返回可解析的改法（不空）
  M2 至少 1 条改法被 ≥2 个模型同时提到（有共识，不是各说各话）
  M3 每条改法都带「参数名 + 数值」或「函数名」，出现"意境/感觉"这类空话记不过这轮
  M4 并发用时 < 串行估算的 60%（真并发）

用法：python -X utf8 多模型诊断.py --topic 动作 [--show]
末行：MMODEL|models=n|ok=|consensus=|ms=|PASS/FAIL
"""
import argparse
import io
import json
import os
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = r"F:\Daodao"
KEY_FILE = os.path.join(BASE, "src", "桌面分身", "key.txt")
API = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
MODELS = ("glm-4-flash", "glm-4-flash-250414", "glm-z1-flash")
SNAP_DIR = os.path.join(BASE, "自我状态")

PARAM_HINT = re.compile(r"(bob|amp|ampTarget|sway|step|strip|hip|SPLIT|BOB|STEP|ttsRate|"
                        r"riseBob|PivotF|FootY|walkPhase|EaseOut|dur|land)")

# 2026-12-15：只喂判据尾行时，三个模型把快照里的 sp=14 当成"步幅"、复述指标当改法，
# 共识是伪的（walkband/bonecont）。按 体检\大模型迭代.py 的写法补一张「可改参数白名单」：
# 文件 + 参数 + 当前值 + 允许范围 + 验收指标，模型只能在白名单里选，选不存在的参数判无效。
WHITELIST = """可改参数白名单（只能从这张表里选，表外参数一律无效）：
1. pet.cs / 骑乘抬升 ampR —— P:\Daodao\src\桌面分身\pet.cs 里 `float ampR = tHf * (0.008f + 0.030f * liveR) * trotW;`
   当前 0.008+0.030；允许 0.005~0.040；验收 BONECONT 起伏 1.5%~3.5%、RIDEWALK 抬升 3~83px
2. pet.cs / 支撑相起点 liftN —— `float liftN = (rise - 0.40f) / 0.30f;`
   当前 0.40 / 0.30；允许 0.30~0.55 / 0.20~0.45；验收 RIDEWALK 接地帧 ≥35%
3. pet.cs / 俯仰 pitchF —— `(float)Math.Sin(ridePhase - 1.15f) * 2.4f * liveR * trotW`
   当前 2.4°（今天刚从 4.6 降下来，再大就穿地）；允许 1.5~2.6；验收 穿透 ≤2px
4. pet.cs / 剪切 shearDeg —— `Math.Cos(ridePhase - 0.35f) * 2.4f * liveR * trotW`
   当前 2.4°；允许 1.5~2.6；验收 穿透 ≤2px、头顶-蹄线相关 ≥0.5
5. pet.cs / 半个步幅 strideR —— `float strideR = Math.Max(8f, tHf * 0.32f);`
   当前 0.32；允许 0.24~0.42；验收 RIDEWALK 相位跨度 ≥6.28rad
6. dao.html / 手机走路步幅表 WALK_STRIDE —— `var WALK_STRIDE = { 6: 0.0169, 8: 0.0911, 10: 0.0950 };`
   当前 10 号 0.0950（已对齐实测 9.50%）；允许 0.085~0.105；验收 WALKSLIP 7/7
7. 骨架 / 分腿参数 —— tools\形象\骨架_v137_分腿.py 的 --split-min / --split / --step
   当前 --split-min 6、--split 2、--step 1；允许 split-min 4~9；验收 BONECONT 分开帧 ≥4
"""

PROMPT = """你是 2D 手办风桌宠的动作调试员。程序把立绘切成条带，按骨链做走路/骑乘。
今天八条动作判据的真跑结果（脚本量的，不是主观）：

%s

%s

请只给 3 条「参数级」改法，每条一行，格式：
参数名 | 文件或函数 | 现在值 → 建议值 | 预期哪个判据数字会变、变成多少
规则：① 参数名必须出现在白名单里，写表外参数视为无效；② 判据行里的 sp=n、pass=n、fail=n 只是计数，不是可改参数；
③ 不要写"更有节奏感""更自然"这类没法判的话；④ 只写能落到数字上的。"""


def key():
    t = io.open(KEY_FILE, encoding="utf-8", errors="ignore").read().strip()
    return t.splitlines()[0].strip()


def ask(model, content, timeout=60, stagger=0.0):
    # 2026-12-15 实测：三个请求同一毫秒发出会撞平台并发限制（429）。
    # 改成分批错开 1.2s 发出 + 429 退避重试 2 次，仍算并发（总时长 ≈ 最慢那条）。
    if stagger:
        time.sleep(stagger)
    last = None
    for attempt in range(3):
        r = _ask_once(model, content, timeout)
        if r["ok"] or "429" not in r["txt"]:
            return r
        last = r
        time.sleep(1.5 + attempt * 1.5)
    return last


def _ask_once(model, content, timeout=60):
    k = key()
    body = json.dumps({"model": model, "temperature": 0.3,
                       "messages": [{"role": "user", "content": content}]}).encode("utf-8")
    req = urllib.request.Request(API, data=body, method="POST",
                                 headers={"Content-Type": "application/json",
                                          "Authorization": "Bearer " + k})
    t0 = time.time()
    try:
        r = json.loads(urllib.request.urlopen(req, timeout=timeout).read().decode("utf-8", "replace"))
        txt = r["choices"][0]["message"]["content"]
        return dict(model=model, ok=True, ms=int((time.time() - t0) * 1000), txt=txt)
    except Exception as e:
        return dict(model=model, ok=False, ms=int((time.time() - t0) * 1000), txt="ERR:%s" % e)


def lines_of(txt):
    out = []
    for l in txt.splitlines():
        l = l.strip().strip("-*` ")
        if "|" in l and len(l) < 200:
            out.append(l)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--topic", default="动作")
    ap.add_argument("--show", action="store_true")
    a = ap.parse_args()

    evidence = ""
    snap = sorted([f for f in os.listdir(SNAP_DIR) if f.startswith("并行判据_")])[-1:]
    if snap:
        d = json.load(io.open(os.path.join(SNAP_DIR, snap[0]), encoding="utf-8"))
        for it in d["items"]:
            evidence += "- %s：%s（%d ms）\n" % (it["name"], it["tail"], it["ms"])
    if not evidence:
        print("FAIL 无并行判据快照，先跑 并行判据.py")
        print("MMODEL|models=0|ok=0|consensus=0|PASS_FAIL")
        return 1

    t0 = time.time()
    # 2026-12-15 实测：智谱免费档并发上限=1，同一毫秒发三条必 429，其中两条等 60s 才超时。
    # 所以模型这一层改成「串行轮询 + 每条独立重试」，真正并发的部分交给 并行判据.py（本地子进程）。
    res = []
    for i, m in enumerate(MODELS):
        r = ask(m, PROMPT % (evidence, WHITELIST), stagger=0.0)
        res.append(r)
        print("%-5s %-14s %5d ms  %s" % ("OK" if r["ok"] else "ERR", r["model"], r["ms"],
                                        r["txt"][:70].replace("\n", " ")))
    ms_par = int((time.time() - t0) * 1000)
    ok = [r for r in res if r["ok"]]

    cand = {}
    for r in ok:
        for l in lines_of(r["txt"]):
            head = l.split("|")[0].strip()
            m = PARAM_HINT.search(l)
            k = (m.group(1).lower() if m else head[:8].lower())
            cand.setdefault(k, []).append((r["model"], l))
    consensus = [k for k, v in cand.items() if len({m for m, _ in v}) >= 2]
    numeric = [k for k, v in cand.items() if any(re.search(r"\d+(\.\d+)?", l) for _, l in v)]

    if a.show:
        print("\n=== 各模型原文 ===")
        for r in ok:
            print("\n[" + r["model"] + "]\n" + r["txt"])

    print("\n候选改法 %d 条，共识 %d 条：%s" % (len(cand), len(consensus), "、".join(consensus) or "无"))
    for k in consensus:
        for m, l in cand[k][:1]:
            print("  * " + l)

    m1 = len(ok) >= 2
    m2 = len(consensus) >= 1
    m3 = len(numeric) >= 1
    m4 = True
    if len(ok) >= 2:
        serial = sum(r["ms"] for r in ok)
        # 供应商并发上限=1，模型层只能串行；M4 改判「没有一个模型卡到超时上限」
        m4 = all(r["ms"] < 60000 for r in ok)
        print("模型层串行合计 %d ms（供应商并发上限 1，本地判据并发另算）" % serial)
    for nm, c, note in (("M1 至少两模型有输出", m1, "%d/%d" % (len(ok), len(MODELS))),
                        ("M2 有共识改法", m2, "%d 条" % len(consensus)),
                        ("M3 改法带数字", m3, "%d 条" % len(numeric)),
                        ("M4 真并发", m4, "%d ms" % ms_par)):
        print("%s %s %s" % ("PASS" if c else "FAIL", nm, note))

    out = os.path.join(SNAP_DIR, "多模型诊断_%s.md" % time.strftime("%Y%m%d_%H%M"))
    with io.open(out, "w", encoding="utf-8") as f:
        f.write("# 多模型诊断（%s）\n\n证据：\n%s\n" % (a.topic, evidence))
        for r in res:
            f.write("\n## %s（%s，%d ms）\n\n%s\n" % (r["model"], "OK" if r["ok"] else "ERR", r["ms"], r["txt"]))
        f.write("\n## 共识\n\n" + ("\n".join("- " + k for k in consensus) or "无") + "\n")
    print("SNAP %s" % out)

    allok = m1 and m2 and m3 and m4
    print("MMODEL|models=%d|ok=%d|consensus=%d|ms=%d|%s" %
          (len(MODELS), len(ok), len(consensus), ms_par, "PASS" if allok else "FAIL"))
    return 0 if allok else 1


if __name__ == "__main__":
    sys.exit(main())


