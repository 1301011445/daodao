# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-18 第36类：长期记忆召回判据 R1-R6
"""记忆召回判据 R1-R6（打真实进程的 /recall 口，不是复刻算法）

正样本 20 条：都来自 记忆.txt / 知识库.txt 里真实存在的一条，问法是人话不是原文。
负样本 8 条：跟库里无关的日常问题，要求几乎不塞东西。

R1 命中率@1 ≥ 0.55（第一条里就有预期关键词）
R2 命中率@3 ≥ 0.85
R3 负样本空召回 ≥ 6/8（允许个别留一条）
R4 注入总长 ≤ 300 字（提示词不能被灌满）
R5 确定性：同一问题连问两次结果完全一致
R6 单次召回耗时 p95 ≤ 50ms（本地文件扫一遍，超过就是算法退化了）

用法：python -X utf8 记忆召回判据.py
输出末行：RECALL|n=6|pass=X|fail=Y|PASS/FAIL
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request

BASE = "http://127.0.0.1:8848/recall?q="

POS = [
    ("你叫什么名字", "名字叫"),
    ("你每天几点换壁纸", "8 点自动换壁纸"),
    ("简报图是发给谁的", "不要微信自动发消息"),
    ("怎么给你做备份", "自己做个备份"),
    ("你有几个形象", "12 个"),
    ("换形象声音会跟着变吗", "每个形象配一种声音"),
    ("翻译走的是哪家", "必应词典"),
    ("英文听觉模型放在哪", "voskmodel_en"),
    ("剪贴板历史怎么调出来", "Win+V"),
    ("电脑卡了先看哪", "卡住先看内存"),
    ("讲平行线怎么引入", "校园里的直线"),
    ("错题本该怎么写", "错题本要写"),
    ("比特币为什么改不了账", "哈希像指纹"),
    ("助记词能拍照存网盘吗", "助记词别拍照"),
    ("有没有保本高收益", "稳赚"),
    ("多边形外角和怎么讲", "量出来的定理"),
    ("百分数怎么引入", "让数学回到生活"),
    ("变量怎么讲才好懂", "变量之舞"),
    ("同声翻译怎么用", "同声翻译"),
    ("备份最多留几份", "留最近 7 份"),
]

NEG = ["今天几号", "1加1等于几", "外面下雨吗", "帮我唱首歌", "你困不困", "现在是几点", "给我讲个笑话", "晚安"]


def call(q, timeout=8):
    url = BASE + urllib.parse.quote(q)
    t0 = time.perf_counter()
    with urllib.request.urlopen(url, timeout=timeout) as r:
        body = r.read().decode("utf-8", "replace")
    ms = (time.perf_counter() - t0) * 1000.0
    return json.loads(body), ms


def main():
    res = {}
    detail = {}
    hit1 = hit3 = 0
    worst_chars = 0
    lat = []
    miss = []
    for q, key in POS:
        try:
            d, ms = call(q)
        except Exception as e:
            res["R2"] = False
            print("CALL_FAIL|%s|%r" % (q, e))
            return 1
        lat.append(ms)
        items = [it["t"] for it in d.get("items", [])]
        worst_chars = max(worst_chars, d.get("chars", 0))
        if items and key in items[0]:
            hit1 += 1
        if any(key in t for t in items[:3]):
            hit3 += 1
        else:
            miss.append((q, key, items[:2]))

    r1 = hit1 / float(len(POS))
    r2 = hit3 / float(len(POS))
    res["R1"] = r1 >= 0.55
    res["R2"] = r2 >= 0.85
    detail["R1"] = "hit@1=%.2f(>=0.55)" % r1
    detail["R2"] = "hit@3=%.2f(>=0.85)" % r2

    empty = 0
    neg_bad = []
    for q in NEG:
        try:
            d, ms = call(q)
        except Exception:
            neg_bad.append((q, "CALL_FAIL"))
            continue
        lat.append(ms)
        n = d.get("n", 0)
        if n == 0:
            empty += 1
        else:
            neg_bad.append((q, d.get("items", [{}])[0].get("t", "")[:20]))
    res["R3"] = empty >= 6
    detail["R3"] = "负样本空召回=%d/8(>=6) 误召=%s" % (empty, neg_bad[:3])

    res["R4"] = worst_chars <= 300
    detail["R4"] = "最大注入=%d 字(<=300)" % worst_chars

    a, _ = call(POS[9][0])
    b, _ = call(POS[9][0])
    res["R5"] = json.dumps(a, ensure_ascii=False, sort_keys=True) == json.dumps(b, ensure_ascii=False, sort_keys=True)
    detail["R5"] = "两次结果一致=%s" % res["R5"]

    lat.sort()
    p95 = lat[int(len(lat) * 0.95) - 1] if len(lat) >= 2 else (lat[0] if lat else 999)
    res["R6"] = p95 <= 50.0
    detail["R6"] = "p95=%.1fms(<=50) n=%d" % (p95, len(lat))

    fails = [k for k in sorted(res) if not res[k]]
    for k in sorted(res):
        print("%s %s %s" % ("PASS" if res[k] else "FAIL", k, detail.get(k, "")))
    if miss:
        print("MISS|" + " | ".join("%s→%s" % (m[0], m[1]) for m in miss))
    print("RECALL|n=%d|pass=%d|fail=%d|%s|hit1=%.2f|hit3=%.2f|chars=%d|p95=%.1fms" % (
        len(res), len(res) - len(fails), len(fails),
        "PASS" if not fails else "FAIL", r1, r2, worst_chars, p95))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())