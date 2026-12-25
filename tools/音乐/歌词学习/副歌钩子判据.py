# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-25 | 第44类：副歌钩子与问句收尾判据 H1-H5
"""副歌钩子判据.py —— 检查三首成品副歌是否好记、有标题句、有具体动作、收尾有留白。

H1 副歌 4 句（3-5 句）且每句 4-10 字（Zoundroom: chorus line 2-7 syllables / 中文按 4-10 字）
H2 副歌至少 1 句含歌名核心词 ≥2 字（hook/title 放在首/末句）
H3 副歌至少 2 句含具体动作或实物动词（不喊口号）
H4 副歌末句为疑问/祈使/否定/留白收尾（吗/呢/吧/啊/不/没/谁/哪/何/？）
H5 副歌至少 2 句共享同一 3 音动机（简化记忆）
用法：python 副歌钩子判据.py
输出：HOOK|song=..|checks=5|pass=..|fail=..|PASS/FAIL
"""
import importlib.util
import sys

SONGS = [
    ("归途的月光", r"F:\Daodao\tools\音乐\故乡歌\故乡歌.py"),
    ("把好日子扛在肩上", r"F:\Daodao\tools\音乐\打工人歌\打工人歌.py"),
    ("少年模样", r"F:\Daodao\tools\音乐\少年歌\少年歌.py"),
]
VERBS = ["照", "暖", "走", "回头", "扛", "点亮", "跑", "跌", "抬头", "看", "等", "点燃", "暖", "牵", "抱", "唱", "写", "推开", "握住"]
TAIL = ["吗", "呢", "吧", "啊", "不", "没", "谁", "哪", "何", "？", "?"]


def load(path):
    spec = importlib.util.spec_from_file_location("hook_m", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def common_len(title, line):
    return sum(1 for ch in set(title) if ch in line and "\u4e00" <= ch <= "\u9fff")


def judge(name, path):
    m = load(path)
    chorus = list(getattr(m, "CHORUS", []))
    lines = [x[0] for x in chorus]
    notes = [x[1] for x in chorus]
    res = []
    ok = 3 <= len(lines) <= 5 and all(4 <= len(l) <= 10 for l in lines)
    res.append(("H1", ok, "句数=%d 长度=%s" % (len(lines), "/".join(str(len(l)) for l in lines))))
    title_hits = [common_len(name, l) for l in lines]
    ok = max(title_hits) >= 2
    res.append(("H2", ok, "标题词命中=%s" % "/".join(str(x) for x in title_hits)))
    verb_cnt = sum(1 for l in lines if any(v in l for v in VERBS))
    ok = verb_cnt >= 2
    res.append(("H3", ok, "具体动作句=%d/4" % verb_cnt))
    tail = lines[-1] if lines else ""
    ok = any(t in tail for t in TAIL)
    res.append(("H4", ok, "末句=%s" % tail))
    motifs = []
    for n in notes:
        motif = tuple(n[:3]) if len(n) >= 3 else ()
        motifs.append(motif)
    dup = max((motifs.count(x) for x in set(motifs)), default=0)
    ok = dup >= 2
    res.append(("H5", ok, "共享动机=%d" % dup))
    p = sum(1 for _, o, _ in res if o)
    f = len(res) - p
    print("HOOK|song=%s|checks=%d|pass=%d|fail=%d|%s" % (name, len(res), p, f, "PASS" if f == 0 else "FAIL"))
    for k, o, detail in res:
        print("  %s %s %s" % ("PASS" if o else "FAIL", k, detail))
    return f


def main():
    if not all(__import__("os").path.exists(p) for _, p in SONGS):
        print("HOOK|NO_FILES|FAIL")
        return 1
    total_fail = sum(judge(n, p) for n, p in SONGS)
    print("HOOKSUM|songs=%d|fail=%d|%s" % (len(SONGS), total_fail, "PASS" if total_fail == 0 else "FAIL"))
    return 0 if total_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())