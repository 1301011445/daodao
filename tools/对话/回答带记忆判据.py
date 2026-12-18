# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-18 第36类：回答带记忆判据 A1-A4
"""回答带记忆判据 A1-A4（打真实 /ask 口，走真模型 + 真召回）

要验的不是「召回列表里有」，而是「最后那句话里用上了」——这是两件事。

A1 记忆类问题 4 问，≥3 问答里出现预期事实（八点/必应/备份/12 个形象这种）
A2 知识类问题 3 问，≥2 问引用库里那条的具体做法（不是泛泛而谈）
A3 回答长度 ≤200 字（人设要求 120 字上下，留点余量），且不出现「作为一个AI/语言模型」自称
A4 无关问题 2 问不被硬塞记忆（回答里不出现「我记得」式乱引，且能正常回答）

用法：python -X utf8 回答带记忆判据.py
输出末行：ANSWER_MEM|n=4|pass=X|fail=Y|PASS/FAIL
"""
import os
import re
import sys
import time
import urllib.parse
import urllib.request

BASE = "http://127.0.0.1:8848/ask?q="

MEM_Q = [
    ("你每天几点换壁纸", ["八点", "8 点", "八 点"]),
    ("翻译走的是哪家", ["必应"]),
    ("怎么给你做备份", ["备份"]),
    ("你有几个形象", ["12", "十二"]),
]

KB_Q = [
    ("讲平行线怎么引入", ["校园", "操场", "教室"]),
    ("错题本该怎么写", ["为什么错", "哪一步"]),
    ("比特币为什么改不了账", ["哈希", "指纹", "改一个字"]),
]

NEU_Q = ["今天几号", "1加1等于几"]

BAD_SELF = ["作为一个AI", "作为AI", "语言模型", "人工智能助手"]


def ask(q, timeout=45):
    url = BASE + urllib.parse.quote(q)
    t0 = time.perf_counter()
    with urllib.request.urlopen(url, timeout=timeout) as r:
        body = r.read().decode("utf-8", "replace")
    return body, (time.perf_counter() - t0) * 1000.0


def main():
    res = {}
    detail = {}
    answers = []
    lat = []

    def get(q):
        try:
            a, ms = ask(q)
        except Exception as e:
            return None, 0, repr(e)
        lat.append(ms)
        return a, ms, ""

    mem_hit = 0
    mem_bad = []
    for q, keys in MEM_Q:
        a, ms, err = get(q)
        answers.append((q, a or err))
        if a and any(k in a for k in keys):
            mem_hit += 1
        else:
            mem_bad.append(q)
    res["A1"] = mem_hit >= 3
    detail["A1"] = "记忆问命中=%d/4(>=3) 未中=%s" % (mem_hit, mem_bad)

    kb_hit = 0
    kb_bad = []
    for q, keys in KB_Q:
        a, ms, err = get(q)
        answers.append((q, a or err))
        if a and any(k in a for k in keys):
            kb_hit += 1
        else:
            kb_bad.append(q)
    res["A2"] = kb_hit >= 2
    detail["A2"] = "知识问引用=%d/3(>=2) 未引=%s" % (kb_hit, kb_bad)

    long_bad = [(q, len(a)) for q, a in answers if a and len(a) > 200]
    self_bad = [q for q, a in answers if a and any(b in a for b in BAD_SELF)]
    res["A3"] = not long_bad and not self_bad
    detail["A3"] = "超200字=%s 自称AI=%s" % (long_bad[:2], self_bad[:2])

    neu_ok = 0
    neu_bad = []
    for q in NEU_Q:
        a, ms, err = get(q)
        answers.append((q, a or err))
        if a and "AIFAIL" not in a and ("我记得" not in a) and len(a) > 0:
            neu_ok += 1
        else:
            neu_bad.append(q)
    res["A4"] = neu_ok >= 2
    detail["A4"] = "无关问正常答=%d/2 失败=%s" % (neu_ok, neu_bad)

    fails = [k for k in sorted(res) if not res[k]]
    for k in sorted(res):
        print("%s %s %s" % ("PASS" if res[k] else "FAIL", k, detail.get(k, "")))
    for q, a in answers:
        print("SAMPLE|%s|%s" % (q, (a or "")[:120].replace("\n", " ")))
    print("ANSWER_MEM|n=%d|pass=%d|fail=%d|%s" % (
        len(res), len(res) - len(fails), len(fails), "PASS" if not fails else "FAIL"))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())