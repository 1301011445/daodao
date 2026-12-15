# -*- coding: utf-8 -*-
"""模型判据：量「道」的在线大脑快不快、稳不稳，以及提示词省了多少。

M1 提示词体量   新版 SYS_ACT 字符数 / 旧版 AskAct 提示词字符数（≤0.60 达标）
M2 主档可用     glm-4-flash 连打两发，两发都非空才算可用（这是日常唯一能用的一档）
M3 主档耗时     两发里取小的那发毫秒数（>8000 记慢）
备档（4.7-flash / 4-air）只登记、不判分：实测当前钥匙对它们直接回 429，程序已加 5 分钟冷却，
不再每问一次就白烧两单。

用法：python 模型判据.py
末行：MODEL|m1=%.2f|main=%d/2|p50=%dms|alt=%d/2|PASS/FAIL
"""
import io, json, os, re, sys, time
import urllib.request

ROOT = r"F:\Daodao"
SRC = os.path.join(ROOT, "src", "桌面分身", "pet.cs")
OLD = os.path.join(ROOT, "src", "桌面分身", "pet.cs.bak_20261215f")
KEY = os.path.join(ROOT, "key.txt")
URL = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
MAIN = "glm-4-flash"
ALT = ["glm-4.7-flash", "glm-4-air"]


def const_chars(path, name):
    txt = io.open(path, encoding="utf-8").read()
    m = re.search(name + r"\s*=\s*((?:\s*\"(?:[^\"\\]|\\.)*\"\s*\+?)+)\s*;", txt)
    if not m:
        return -1
    return sum(len(p) for p in re.findall(r"\"((?:[^\"\\]|\\.)*)\"", m.group(1)))


def old_askact_chars(path):
    txt = io.open(path, encoding="utf-8").read()
    i = txt.find("string AskAct(string q)")
    if i < 0:
        return -1
    a = txt.find("JStr(", i)
    b = txt.find("));", a)
    seg = txt[a:b] if b > a else txt[a:a + 4000]
    return sum(len(p) for p in re.findall(r"\"((?:[^\"\\]|\\.)*)\"", seg))


def ask(key, model, q="回两个字。"):
    body = {"model": model, "messages": [
        {"role": "system", "content": "你是测试探针，只回一句简短中文。"},
        {"role": "user", "content": q}], "temperature": 0.3, "max_tokens": 40}
    req = urllib.request.Request(URL, data=json.dumps(body).encode("utf-8"),
                                 headers={"Authorization": "Bearer " + key,
                                          "Content-Type": "application/json"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            j = json.loads(r.read().decode("utf-8"))
            return int((time.time() - t0) * 1000), len(j["choices"][0]["message"]["content"] or ""), None
    except Exception as e:
        return int((time.time() - t0) * 1000), 0, str(e)[:80]


def main():
    if not os.path.exists(KEY):
        print("MODEL|m1=-|main=0/2|p50=0ms|alt=0/2|FAIL 没有 key.txt")
        return 1
    key = io.open(KEY, encoding="utf-8").read().strip()
    new_n, old_n = const_chars(SRC, "SYS_ACT"), old_askact_chars(OLD)
    m1 = (new_n / old_n) if old_n > 0 and new_n > 0 else -1
    print("  M1 提示词体量  新版 %d 字 / 旧版 %d 字 = %.2f（≤0.60 达标）" % (new_n, old_n, m1))

    ok, lat = 0, []
    for i in range(2):
        ms, ln, err = ask(key, MAIN)
        if ln:
            ok += 1; lat.append(ms)
        print("  M2 主档        %s 第%d发 %s %5dms%s" % (MAIN, i + 1, "OK " if ln else "FAIL", ms, ("  " + err) if err else ""))
        time.sleep(2)
    p50 = min(lat) if lat else 0
    print("  M3 主档耗时    %dms（>8000 记慢）" % p50)

    alt_ok = 0
    for m in ALT:
        ms, ln, err = ask(key, m)
        if ln: alt_ok += 1
        print("  备档          %-14s %s %5dms%s" % (m, "OK " if ln else "429/不可用", ms, ("  " + err) if err else ""))
    print("  备档结论      当前 %d/2 可用；程序已给 429 档加 5 分钟冷却，不再每问白烧两单" % alt_ok)

    badge = "PASS" if (0 < m1 <= 0.60 and ok == 2 and p50 <= 8000) else "FAIL"
    print("MODEL|m1=%.2f|main=%d/2|p50=%dms|alt=%d/2|%s" % (m1, ok, p50, alt_ok, badge))
    return 0 if badge == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
