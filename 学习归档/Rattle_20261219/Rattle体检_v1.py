#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rattle体检.py — 核查 Anthropic 开源语言 Rattle 的仓库原文宣称与硬门槛（2026-12-19 第1版）

用法：
  python3 Rattle体检.py <抓取目录>
抓取目录需含：raw_README.md、raw_rattle_README.md、raw_rattle_docs_THREAT_MODEL.md、
raw_rattle_docs_GUIDE.md、raw_skills_rattle_SKILL.md、raw_skills_antt_SKILL.md、repo.html
（由 curl 从 github.com/anthropics/rattle 原文抓取，raw.githubusercontent.com/anthropics/rattle/main/）

判据：
  R1 三件套目录（rattle/ antt/ x86-model/）在 README 表格中 3/3
  R2 预览免责声明：Research preview + Not maintained + not security audited 全部出现
  R3 三目标（Correctness / Fast compilation 10x debug & <100ms / Fast binaries O3）以 goals/aims 表述
  R4 信任边界 ≥4 项：AnTT、前端、机器模型、rattle 可执行文件、build 被信任
  R5 未证明构建无保证：README 含 makes no guarantees for a program that's built without proofs
  R6 平台与缺口：仅 x86-64 Linux；GUIDE 有 What is missing 且条目 ≥6
  R7 许可证：仓库页 Apache-2.0 license + README Apache License 2.0
  R8 两个 Agent Skill（rattle/antt）frontmatter 齐全（name/description/license）
  R9 本机构建门槛（真读本机）：门槛 RAM≥16GiB、disk≥10GB；自举 RAM≥32GiB、12核4–6h
  R10 人气：仓库页 stargazerCount（信息项，≥8600 截图值即 PASS）
"""
import os, re, sys

def rd(d, n):
    p = os.path.join(d, n)
    try:
        return open(p, encoding="utf-8", errors="replace").read()
    except OSError:
        return ""

def mem_gb():
    try:
        for l in open("/proc/meminfo"):
            if l.startswith("MemTotal:"):
                return int(l.split()[1]) / 1024 / 1024
    except OSError:
        pass
    return 0.0

def disk_gb(path="."):
    try:
        st = os.statvfs(path)
        return st.f_bavail * st.f_frsize / 1024 ** 3
    except OSError:
        return 0.0

def main():
    d = sys.argv[1] if len(sys.argv) > 1 else "."
    readme = rd(d, "raw_README.md")
    rreadme = rd(d, "raw_rattle_README.md")
    threat = rd(d, "raw_rattle_docs_THREAT_MODEL.md")
    guide = rd(d, "raw_rattle_docs_GUIDE.md")
    sk1 = rd(d, "raw_skills_rattle_SKILL.md")
    sk2 = rd(d, "raw_skills_antt_SKILL.md")
    html = rd(d, "repo.html")
    res = []

    # R1
    hit = sum(1 for k in ("rattle/", "antt/", "x86-model/") if ("`%s`" % k) in readme or ("[`%s`]" % k) in readme)
    res.append(("R1", hit == 3, "%d/3" % hit))
    # R2
    hit = sum(1 for k in ("Research preview. Not maintained and not accepting contributions.",
                         "not security audited", "should not be used for deployment") if k in readme)
    res.append(("R2", hit == 3, "%d/3" % hit))
    # R3
    hit = 0
    if re.search(r"\*\*Correctness\*\*", readme): hit += 1
    if ("10x faster debug builds" in readme or "10x faster debug builds" in readme.replace("\n", " ")) and "100ms" in readme: hit += 1
    if re.search(r"\*\*Fast binaries\*\*.*O3", readme, re.S): hit += 1
    res.append(("R3", hit == 3, "%d/3" % hit))
    # R4
    pats = [("AnTT", r"\*\*AnTT\*\*"), ("前端", r"\*\*The front end\*\*"), ("机器模型", r"\*\*The machine model\*\*"),
            ("rattle可执行", r"\*\*The\s+`?rattle`?\*\*\s*\*\*executable\*\*|\*\*The\s+rattle\s+\*\*executable\*\*|`rattle`\s*\*\*executable\*\*"),
            ("build", r"\*\*The build\*\*")]
    names = [n for n, p in pats if re.search(p, threat)]
    res.append(("R4", len(names) >= 4, "%d/%d %s" % (len(names), len(pats), ",".join(names))))
    # R5
    ok = "makes no guarantees for a program that's built without proofs" in readme
    res.append(("R5", ok, "ok" if ok else "缺"))
    # R6
    m = re.search(r"## What is missing\n(.*?)(\n## |\Z)", guide, re.S)
    items = len(re.findall(r"^- \*\*", m.group(1), re.M)) if m else 0
    plat = "x86-64 Linux" in rreadme
    res.append(("R6", plat and items >= 6, "平台=%s 缺口=%d条" % (plat, items)))
    # R7
    a = "Apache-2.0 license" in html; b = "Apache License 2.0" in readme
    res.append(("R7", a and b, "html=%s readme=%s" % (a, b)))
    # R8
    def fm(t, nm):
        m = re.match(r"---\n(.*?)\n---", t, re.S)
        if not m: return False
        f = m.group(1)
        return ("name: %s" % nm) in f and "description:" in f and "license: Apache-2.0" in f
    ok1, ok2 = fm(sk1, "rattle"), fm(sk2, "antt")
    res.append(("R8", ok1 and ok2, "rattle=%s antt=%s" % (ok1, ok2)))
    # R9
    ram, disk = mem_gb(), disk_gb("/")
    ok = ram >= 16 and disk >= 10
    res.append(("R9", ok, "本机RAM=%.1fGiB(需≥16,自举≥32) 根分区可用盘=%.1fGB(需≥10) 核=%s" % (ram, disk, os.cpu_count())))
    # R10
    m = re.search(r'"stargazerCount":(\d+)', html)
    stars = int(m.group(1)) if m else 0
    res.append(("R10", stars >= 8600, str(stars)))

    p = sum(1 for _, ok, _ in res if ok)
    f = len(res) - p
    verdict = "PASS" if f == 0 else "FAIL"
    for k, ok, note in res:
        print("%s %s  %s" % (k, "PASS" if ok else "FAIL", note))
    print("RATTLE|checks=%d|pass=%d|fail=%d|%s|stars=%d|ram=%.1f|disk=%.1f" % (len(res), p, f, verdict, stars, ram, disk))

if __name__ == "__main__":
    main()