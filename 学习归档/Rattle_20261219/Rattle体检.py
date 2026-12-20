#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rattle体检.py v2.0 — Anthropic Rattle 仓库「宣称 vs 原文证据 vs 本机门槛」核查（2026-12-19）

v1→v2 优化点（逐条对应 v1 的毛病）：
  1. 自抓取：--fetch DIR 直接从 GitHub 取原文与仓库页，不必手工 curl；--offline 只用本地缓存。
  2. R3 去重复条件：只在 README 的 Goals 段（## Overview 之前）查「aims for 10x faster debug builds…less than 100ms」，
     把「目标措辞」与「已达成」分开，不再把正文任意位置出现 100ms 当通过。
  3. R4 改为解析 THREAT_MODEL「## What is trusted」段的 7 个条目名并逐个比对，另查「borrow checker and proof generator are not trusted」。
  4. R9 扩成完整门槛：RAM≥16GiB、根分区≥10GB、x86_64、AVX2、gcc、bazel、rustup/rustc/cargo，逐项报缺；支持 RATTLE_FAKE_MACHINE 注入（仅 selftest 用）。
  5. 判据分两层：G 门（决定 VERDICT）与 I 信息项（星标、preliminary 标注数），人气不再影响工程结论。
  6. 新增 --selftest：真实原文为基线，逐条破坏 9 个门，验证每个门都会翻 FAIL（防假 PASS）。
  7. 新增 --json 输出结构化结果，便于归档对比；同一输入两次运行结果逐字节一致（确定性）。
"""
import argparse, hashlib, json, os, platform, re, shutil, subprocess, sys, tempfile, time, urllib.request

RAW = "https://raw.githubusercontent.com/anthropics/rattle/main/"
PAGE = "https://github.com/anthropics/rattle"
FILES = [
    ("raw_README.md", RAW + "README.md"),
    ("raw_rattle_README.md", RAW + "rattle/README.md"),
    ("raw_rattle_docs_THREAT_MODEL.md", RAW + "rattle/docs/THREAT_MODEL.md"),
    ("raw_rattle_docs_GUIDE.md", RAW + "rattle/docs/GUIDE.md"),
    ("raw_skills_rattle_SKILL.md", RAW + "skills/rattle/SKILL.md"),
    ("raw_skills_antt_SKILL.md", RAW + "skills/antt/SKILL.md"),
    ("repo.html", PAGE),
]


def fetch_one(url, dst, ua="curl/8"):
    req = urllib.request.Request(url, headers={"User-Agent": ua})
    with urllib.request.urlopen(req, timeout=40) as r:
        data = r.read()
    with open(dst, "wb") as f:
        f.write(data)
    return len(data)


def do_fetch(d):
    os.makedirs(d, exist_ok=True)
    for name, url in FILES:
        ua = "Mozilla/5.0" if name == "repo.html" else "curl/8"
        try:
            n = fetch_one(url, os.path.join(d, name), ua)
            print("FETCH %s %dB" % (name, n))
        except Exception as e:  # 保留旧缓存，不中断
            print("FETCH %s FAIL %s" % (name, e))


def rd(d, n):
    try:
        return open(os.path.join(d, n), encoding="utf-8", errors="replace").read()
    except OSError:
        return ""


def mem_gb():
    try:
        for l in open("/proc/meminfo"):
            if l.startswith("MemTotal:"):
                return round(int(l.split()[1]) / 1024 / 1024, 1)
    except OSError:
        pass
    return 0.0


def disk_gb(path="/"):
    try:
        st = os.statvfs(path)
        return round(st.f_bavail * st.f_frsize / 1024 ** 3, 1)
    except OSError:
        return 0.0


def machine():
    """本机门槛画像；RATTLE_FAKE_MACHINE 仅供 selftest 注入。"""
    fake = os.environ.get("RATTLE_FAKE_MACHINE")
    if fake:
        m = {"ram": 64.0, "disk": 100.0, "arch": "x86_64", "avx2": True,
             "tools": {"gcc", "bazel", "rustup", "rustc", "cargo"}}
        for kv in fake.split(","):
            if "=" in kv:
                k, v = kv.split("=", 1)
                if k in ("ram", "disk"):
                    m[k] = float(v)
                elif k == "arch":
                    m["arch"] = v
                elif k == "avx2":
                    m["avx2"] = v == "1"
                elif k == "tools":
                    m["tools"] = set(x for x in v.split("+") if x)
        return m
    arch = platform.machine()
    avx2 = False
    try:
        avx2 = any("avx2" in l.split(":", 1)[1].split() for l in open("/proc/cpuinfo") if l.startswith("flags"))
    except OSError:
        pass
    tools = {t for t in ("gcc", "bazel", "bazelisk", "rustup", "rustc", "cargo") if shutil.which(t)}
    # bazelisk 装在 PATH 上就叫 bazel；这里 bazel 与 bazelisk 任一满足
    return {"ram": mem_gb(), "disk": disk_gb("/"), "arch": arch, "avx2": avx2, "tools": tools}


def evaluate(d, mach=None):
    mach = mach or machine()
    readme = rd(d, "raw_README.md")
    rreadme = rd(d, "raw_rattle_README.md")
    threat = rd(d, "raw_rattle_docs_THREAT_MODEL.md")
    guide = rd(d, "raw_rattle_docs_GUIDE.md")
    sk1 = rd(d, "raw_skills_rattle_SKILL.md")
    sk2 = rd(d, "raw_skills_antt_SKILL.md")
    html = rd(d, "repo.html")
    gates, infos = [], []

    # G1 三件套
    hit = sum(1 for k in ("rattle/", "antt/", "x86-model/") if ("`%s`" % k) in readme)
    gates.append(("G1", "三件套目录在 README 表格", hit == 3, "%d/3" % hit))

    # G2 预览免责三条
    need = ("Research preview. Not maintained and not accepting contributions.",
            "not security audited", "should not be used for deployment")
    hit = sum(1 for k in need if k in readme)
    gates.append(("G2", "研究预览/不维护/未审计 免责", hit == 3, "%d/3" % hit))

    # G3 三目标只认 Goals 段的 goals/aims 措辞
    goals_part = readme.split("## Overview", 1)[0] if "## Overview" in readme else ""
    c1 = "**Correctness**" in goals_part
    c2 = "**Fast compilation**" in goals_part and "aims for 10x faster debug builds than Rust" in goals_part and "less than 100ms from an edit to a binary" in goals_part
    c3 = "**Fast binaries**" in goals_part and "O3 backend" in goals_part
    gates.append(("G3", "三目标在 Goals 段以 aims for 表述", c1 and c2 and c3, "%d/3" % (c1 + c2 + c3)))

    # G4 信任边界：解析 What is trusted 的 bullet 名
    m = re.search(r"## What is trusted\n(.*?)(?:\n### |\n## |\Z)", threat, re.S)
    sec = m.group(1) if m else ""
    names = set()
    for ln in sec.splitlines():
        if not ln.startswith("- "):
            continue
        head = ln[2:].split(":", 1)[0]
        n2 = re.sub(r"[`*]", "", head).strip().lower()
        if n2.startswith("the "):
            n2 = n2[4:]
        names.add(n2)
    expect = ["antt", "front end", "definitions", "machine model", "driver", "rattle executable", "build"]
    miss = [e for e in expect if e not in names]
    notrust = "borrow checker and proof generator are not trusted" in threat
    gates.append(("G4", "信任基 7 项 + 借检/证明生成器不被信任", (not miss) and notrust,
                  "%d/7 缺=%s 不被信任句=%s" % (7 - len(miss), ",".join(miss) or "无", notrust)))

    # G5 未证明构建无保证
    ok = "makes no guarantees for a program that's built without proofs" in readme and "makes no guarantees for these builds" in rreadme
    gates.append(("G5", "未证明构建无任何保证（两处 README）", ok, "ok" if ok else "缺"))

    # G6 平台 + 缺口
    m = re.search(r"## What is missing\n(.*?)(?:\n## |\Z)", guide, re.S)
    items = re.findall(r"^- \*\*", m.group(1), re.M) if m else []
    plat = "x86-64 Linux" in rreadme
    gates.append(("G6", "仅 x86-64 Linux 且 GUIDE 缺口 ≥6 条", plat and len(items) >= 6, "平台=%s 缺口=%d条" % (plat, len(items))))

    # G7 许可证
    a, b = "Apache-2.0 license" in html, "Apache License 2.0" in readme
    gates.append(("G7", "Apache-2.0 两处标注", a and b, "html=%s readme=%s" % (a, b)))

    # G8 两个 Agent Skill frontmatter
    def fm_ok(t, nm):
        m = re.match(r"---\n(.*?)\n---", t, re.S)
        if not m:
            return False
        f = m.group(1)
        return re.search(r"^name:\s*%s\s*$" % nm, f, re.M) is not None and re.search(r"^description:\s*\S", f, re.M) is not None and re.search(r"^license:\s*Apache-2\.0\s*$", f, re.M) is not None
    o1, o2 = fm_ok(sk1, "rattle"), fm_ok(sk2, "antt")
    gates.append(("G8", "两个 Skill frontmatter（name/description/license）", o1 and o2, "rattle=%s antt=%s" % (o1, o2)))

    # G9 本机构建门槛
    tl = mach["tools"]
    has_gcc, has_bazel, has_rust = "gcc" in tl, ("bazel" in tl or "bazelisk" in tl), {"rustup", "rustc", "cargo"} <= tl
    lack = []
    if mach["ram"] < 16: lack.append("RAM<16GiB")
    if mach["disk"] < 10: lack.append("盘<10GB")
    if mach["arch"] != "x86_64": lack.append("非x86_64")
    if not mach["avx2"]: lack.append("无AVX2")
    if not has_gcc: lack.append("无gcc")
    if not has_bazel: lack.append("无bazel")
    if not has_rust: lack.append("无rust工具链")
    gates.append(("G9", "本机可编译 Rattle", not lack,
                  "RAM=%.1fGiB 盘=%.1fGB 核=%s 缺=[%s]" % (mach["ram"], mach["disk"], os.cpu_count(), ",".join(lack) or "无")))

    # I 信息项
    m = re.search(r'"stargazerCount":(\d+)', html)
    stars = int(m.group(1)) if m else 0
    infos.append(("I1", "GitHub 星标", stars > 0, str(stars)))
    prelim = len(re.findall(r"preliminary", readme + rreadme, re.I))
    infos.append(("I2", "官方自标 preliminary 次数", True, str(prelim)))
    return gates, infos


def report(gates, infos, js=None):
    p = sum(1 for _, _, ok, _ in gates if ok)
    f = len(gates) - p
    for k, name, ok, note in gates:
        print("%s %s  %s | %s" % (k, "PASS" if ok else "FAIL", name, note))
    for k, name, ok, note in infos:
        print("%s INFO  %s=%s" % (k, name, note))
    line = "RATTLE|gates=%d|pass=%d|fail=%d|%s|stars=%d" % (len(gates), p, f, "PASS" if f == 0 else "FAIL", infos[0][3] and int(infos[0][3]) or 0)
    print(line)
    if js:
        with open(js, "w", encoding="utf-8") as fp:
            json.dump({"gates": [{"id": k, "name": n, "pass": ok, "note": note} for k, n, ok, note in gates],
                       "infos": [{"id": k, "name": n, "note": note} for k, n, _, note in infos], "summary": line}, fp, ensure_ascii=False, indent=1)


def selftest(src):
    """以真实抓取目录为基线：正例 G1–G8 全过；逐条破坏对应判据必须翻 FAIL；G9 用注入机器画像验证。"""
    if not rd(src, "raw_README.md"):
        print("SELFTEST 需要真实抓取目录作基线: %s" % src); return 1
    tmp = tempfile.mkdtemp(prefix="rattle_st_")
    okp = 0
    def run(mut, fake="ram=64,disk=100,arch=x86_64,avx2=1,tools=gcc+bazel+rustup+rustc+cargo"):
        dd = os.path.join(tmp, "case")
        if os.path.isdir(dd): shutil.rmtree(dd)
        shutil.copytree(src, dd)
        mut(dd)
        os.environ["RATTLE_FAKE_MACHINE"] = fake
        try:
            g, _ = evaluate(dd)
        finally:
            os.environ.pop("RATTLE_FAKE_MACHINE", None)
        return {k: ok for k, _, ok, _ in g}
    tests = [("基线(注入达标机器)", lambda d: None, None, None)]
    def edit(fn, a, b):
        return lambda d: open(os.path.join(d, fn), "w", encoding="utf-8").write(open(os.path.join(d, fn), encoding="utf-8").read().replace(a, b, 1))
    tests += [
        ("G1 删 antt/", edit("raw_README.md", "`antt/`", "`anttx/`"), "G1", False),
        ("G2 删 Research preview", edit("raw_README.md", "Research preview. ", ""), "G2", False),
        ("G3 把 aims for 改成 delivers", edit("raw_README.md", "aims for 10x faster", "delivers 10x faster"), "G3", False),
        ("G4 删 The driver 条目", edit("raw_rattle_docs_THREAT_MODEL.md", "- **The driver**: We trust the code that invokes AnTT, acts on its answer and writes the executable.\n", ""), "G4", False),
        ("G5 删无保证句", edit("raw_README.md", "makes no guarantees for a program that's built without proofs", "guarantees everything"), "G5", False),
        ("G6 删 x86-64 Linux", edit("raw_rattle_README.md", "x86-64 Linux", "some OS"), "G6", False),
        ("G7 删 html 许可证", edit("repo.html", "Apache-2.0 license", "MIT license"), "G7", False),
        ("G8 删 skill frontmatter", edit("raw_skills_antt_SKILL.md", "---\n", "", ), "G8", False),
        ("G9 注入 RAM=8", lambda d: None, "G9", False),
    ]
    for label, mut, gid, want in tests:
        if label.startswith("G9"):
            r = run(mut, fake="ram=8,disk=100,arch=x86_64,avx2=1,tools=gcc+bazel+rustup+rustc+cargo")
        else:
            r = run(mut)
        if gid is None:
            good = all(r.values())
        else:
            good = r[gid] == want
        okp += good
        print("ST %s  %s%s" % ("PASS" if good else "FAIL", label, "" if gid is None else " -> %s=%s" % (gid, r[gid])))
    shutil.rmtree(tmp, ignore_errors=True)
    print("SELFTEST|checks=%d|pass=%d|%s" % (len(tests), okp, "PASS" if okp == len(tests) else "FAIL"))
    return 0 if okp == len(tests) else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir", nargs="?", default=".")
    ap.add_argument("--fetch", action="store_true", help="先重新抓取原文到 dir")
    ap.add_argument("--selftest", action="store_true", help="以 dir 为真实基线跑判据自检")
    ap.add_argument("--json", default="", help="结果另存 JSON")
    a = ap.parse_args()
    if a.fetch:
        do_fetch(a.dir)
    if a.selftest:
        sys.exit(selftest(a.dir))
    g, i = evaluate(a.dir)
    report(g, i, a.json or None)
    sys.exit(0 if all(ok for _, _, ok, _ in g) else 1)


if __name__ == "__main__":
    main()