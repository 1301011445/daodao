#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""道 · LLM Wiki 体检判据 v1.0（对标 Karpathy《LLM Wiki》gist 的三层/三操作）

用法:
  python3 wiki体检.py [--root 目录] [--bench N] [--selftest]
输出:
  每条 W1..W8 一行 PASS/FAIL，末尾 WIKICHK|checks=8|pass=..|fail=..|PASS|... 汇总行
退出码: 0=PASS 1=FAIL
"""
import argparse, hashlib, os, re, shutil, sys, tempfile, time
from datetime import date, datetime
from pathlib import Path

LINK_RE = re.compile(r"\[\[([^\]\|#]+)(?:\|[^\]]*)?\]\]")
LOG_RE = re.compile(r"^## \[(\d{4}-\d{2}-\d{2})\] (ingest|query|lint|apply|update) \| \S")


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_fm(text: str):
    """返回 (frontmatter dict, body str)；无 frontmatter 时返回 ({}, text)"""
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return {}, text
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return {}, text
    fm = {}
    for ln in lines[1:end]:
        if ":" in ln:
            k, v = ln.split(":", 1)
            fm[k.strip()] = v.strip()
    return fm, "\n".join(lines[end + 1:])


def as_list(v: str):
    v = (v or "").strip()
    if v.startswith("[") and v.endswith("]"):
        v = v[1:-1]
    return [x.strip() for x in v.split(",") if x.strip()]


def check(root: Path):
    root = Path(root)
    raw, wiki = root / "raw", root / "wiki"
    pages = sorted(p.stem for p in wiki.glob("*.md")) if wiki.is_dir() else []
    res = []  # (code, name, ok, detail)
    info = {}

    # ---------- W1 raw 层完整性：SHA256SUMS 与 raw/ 一一对应且哈希一致 ----------
    sums = raw / "SHA256SUMS.txt"
    listed, bad, miss = {}, [], []
    if sums.is_file():
        for ln in read(sums).split("\n"):
            ln = ln.strip()
            if not ln:
                continue
            parts = ln.split(None, 1)
            if len(parts) == 2:
                listed[parts[1].strip().lstrip("*")] = parts[0].strip().lower()
    files = sorted(p.name for p in raw.glob("*") if p.is_file() and p.name != "SHA256SUMS.txt") if raw.is_dir() else []
    for name, want in listed.items():
        fp = raw / name
        if not fp.is_file():
            miss.append(name)
        elif sha256(fp) != want:
            bad.append(name)
    unlisted = [n for n in files if n not in listed]
    ok1 = bool(files) and not bad and not miss and not unlisted
    res.append(("W1", "raw层哈希一致", ok1, f"files={len(files)} bad={len(bad)} miss={len(miss)} unlisted={len(unlisted)}"))
    info["raw"] = len(files)

    # ---------- W2 frontmatter：每页四键齐全、标签≥1、更新是合法日期且≤今天 ----------
    fms, bodies = {}, {}
    bad2 = []
    today = date.today()
    for name in pages:
        fm, body = parse_fm(read(wiki / f"{name}.md"))
        fms[name], bodies[name] = fm, body
        why = []
        for k in ("标题", "标签", "来源", "更新"):
            if not fm.get(k):
                why.append(f"缺{k}")
        if fm.get("标签") and len(as_list(fm["标签"])) < 1:
            why.append("标签空")
        if fm.get("更新"):
            try:
                d = datetime.strptime(fm["更新"], "%Y-%m-%d").date()
                if d > today:
                    why.append("更新晚于今天")
            except ValueError:
                why.append("更新非YYYY-MM-DD")
        if why:
            bad2.append(f"{name}({','.join(why)})")
    ok2 = len(pages) > 0 and not bad2
    info["pages"] = len(pages)
    res.append(("W2", "frontmatter四键齐全", ok2, f"pages={len(pages)} bad={len(bad2)}" + ((" " + "; ".join(bad2)) if bad2 else "")))

    # 全量链接统计
    idx_path = root / "index.md"
    idx_links = LINK_RE.findall(read(idx_path)) if idx_path.is_file() else []
    idx_set = {s.strip() for s in idx_links}
    all_links, inbound = {}, {n: set() for n in pages}
    for name in pages:
        ls = [s.strip() for s in LINK_RE.findall(read(wiki / f"{name}.md"))]
        all_links[name] = ls
        for t in ls:
            if t in inbound and t != name:
                inbound[t].add(name)
    page_set = set(pages)

    # ---------- W3 index 全覆盖：index 的 [[..]] == wiki/*.md，不多不少 ----------
    missing = sorted(page_set - idx_set)
    extra = sorted(t for t in idx_set if t not in page_set)
    ok3 = idx_path.is_file() and not missing and not extra
    res.append(("W3", "index全覆盖", ok3, f"missing={len(missing)} extra={len(extra)}" + ((" " + ",".join(missing[:3])) if missing else "")))

    # ---------- W4 无死链：所有 [[..]] 都指向存在的页 ----------
    dead = []
    for src, ls in [("index.md", sorted(idx_set))] + [(n, all_links[n]) for n in pages]:
        for t in ls:
            if t not in page_set:
                dead.append(f"{src}->{t}")
    ok4 = not dead
    res.append(("W4", "零死链", ok4, f"dead={len(dead)}"))
    info["links"] = len(idx_links) + sum(len(v) for v in all_links.values())

    # ---------- W5 零孤儿页：每页至少有 1 条来自其他 wiki 页的入链 ----------
    orphans = sorted(n for n in pages if not inbound[n])
    ok5 = len(pages) > 0 and not orphans
    res.append(("W5", "零孤儿页", ok5, f"orphans={len(orphans)}" + ((" " + ",".join(orphans[:3])) if orphans else "")))
    info["orphans"] = len(orphans)

    # ---------- W6 来源可溯：frontmatter 的 来源 非空且每个文件在 raw/ 存在 ----------
    bad6 = []
    for n in pages:
        srcs = as_list(fms[n].get("来源", ""))
        if not srcs:
            bad6.append(n + "(空)")
            continue
        for s in srcs:
            if not (root / s).is_file():
                bad6.append(f"{n}({s}不存在)")
    ok6 = len(pages) > 0 and not bad6
    res.append(("W6", "来源可溯", ok6, f"bad={len(bad6)}" + ((" " + "; ".join(bad6[:3])) if bad6 else "")))

    # ---------- W7 日志规范：每条 ## 都是 `## [YYYY-MM-DD] op | 标题`，且 ≥1 条 ----------
    log_path = root / "log.md"
    log_bad, log_n = [], 0
    if log_path.is_file():
        for ln in read(log_path).split("\n"):
            if ln.startswith("## "):
                if LOG_RE.match(ln):
                    log_n += 1
                else:
                    log_bad.append(ln[:40])
    ok7 = log_path.is_file() and log_n >= 1 and not log_bad
    res.append(("W7", "日志前缀规范", ok7, f"entries={log_n} bad={len(log_bad)}"))
    info["logs"] = log_n

    # ---------- W8 反空壳：每页正文（去 frontmatter）≥ 200 字符 ----------
    short = [f"{n}({len(bodies[n].strip())})" for n in pages if len(bodies[n].strip()) < 200]
    ok8 = len(pages) > 0 and not short
    res.append(("W8", "正文≥200字", ok8, f"short={len(short)} min={min([len(bodies[n].strip()) for n in pages], default=0)}"))

    return res, info


def run(root: Path, verbose=True):
    t0 = time.time()
    res, info = check(root)
    ms = int((time.time() - t0) * 1000)
    p = sum(1 for r in res if r[2])
    f = len(res) - p
    if verbose:
        for code, name, ok, detail in res:
            print(f"{code} {name} {'PASS' if ok else 'FAIL'} {detail}")
        print(f"WIKICHK|checks={len(res)}|pass={p}|fail={f}|{'PASS' if f == 0 else 'FAIL'}|pages={info.get('pages', '')}|links={info.get('links', 0)}|orphans={info.get('orphans', 0)}|raw={info.get('raw', 0)}|logs={info.get('logs', 0)}|ms={ms}")
    return f == 0


def bench(n: int):
    """合成 N 页的 wiki（环状互链 + index + log）跑体检，验证「~百页只靠 index 可导航」的规模是否仍然全绿、耗时多少"""
    with tempfile.TemporaryDirectory() as td:
        r = Path(td)
        (r / "raw").mkdir(); (r / "wiki").mkdir()
        rawf = r / "raw" / "src.md"; rawf.write_text("source", encoding="utf-8")
        (r / "raw" / "SHA256SUMS.txt").write_text(f"{sha256(rawf)}  src.md\n", encoding="utf-8")
        names = [f"页{i:04d}" for i in range(n)]
        for i, nm in enumerate(names):
            nxt = names[(i + 1) % n]
            (r / "wiki" / f"{nm}.md").write_text(
                f"---\n标题: {nm}\n标签: [bench]\n来源: [raw/src.md]\n更新: {date.today().isoformat()}\n---\n\n" + ("内容。" * 80) + f"\n\n见 [[{nxt}]]。\n", encoding="utf-8")
        (r / "index.md").write_text("# index\n\n" + "\n".join(f"- [[{nm}]] — 占位" for nm in names) + "\n", encoding="utf-8")
        (r / "log.md").write_text("# 日志\n\n## [2026-12-19] lint | bench\n", encoding="utf-8")
        t0 = time.time(); ok = run(r, verbose=False); ms = int((time.time() - t0) * 1000)
        print(f"BENCH|pages={n}|ms={ms}|{'PASS' if ok else 'FAIL'}")


def selftest(root: Path):
    """负样本：逐项破坏一个副本，判据必须抓到对应 W 项 FAIL"""
    cases = []
    def fresh():
        td = tempfile.mkdtemp(); dst = os.path.join(td, "w"); shutil.copytree(root, dst); return dst
    # 1 改 raw 原文 → W1
    d = fresh(); p = Path(d) / "raw" / "karpathy-llm-wiki.md"; p.write_text(p.read_text(encoding="utf-8") + "\n改一行\n", encoding="utf-8")
    cases.append(("W1", d))
    # 2 删一页 frontmatter → W2
    d = fresh(); pages = sorted((Path(d) / "wiki").glob("*.md")); t = pages[0].read_text(encoding="utf-8"); pages[0].write_text(t.split("---", 2)[2], encoding="utf-8")
    cases.append(("W2", d))
    # 3 从 index 删一行 → W3
    d = fresh(); ip = Path(d) / "index.md"; ip.write_text("\n".join(ln for ln in ip.read_text(encoding="utf-8").split("\n") if "概念_三层架构" not in ln), encoding="utf-8")
    cases.append(("W3", d))
    # 4 死链 → W4
    d = fresh(); ip = Path(d) / "index.md"; ip.write_text(ip.read_text(encoding="utf-8") + "\n- [[不存在的页]]\n", encoding="utf-8")
    cases.append(("W4", d))
    # 5 孤儿页：加一页不被任何页链到（index 里也链，所以只让 wiki 页无入链）→ W5
    d = fresh(); (Path(d) / "wiki" / "概念_孤岛.md").write_text("---\n标题: 孤岛\n标签: [x]\n来源: [raw/karpathy-llm-wiki.md]\n更新: 2026-12-19\n---\n\n" + "孤岛内容。" * 50 + "\n\n自引 [[概念_孤岛]]。\n", encoding="utf-8")
    ip = Path(d) / "index.md"; ip.write_text(ip.read_text(encoding="utf-8") + "\n- [[概念_孤岛]] — 孤儿\n", encoding="utf-8")
    cases.append(("W5", d))
    # 6 来源指向不存在文件 → W6
    d = fresh(); p = Path(d) / "wiki" / "概念_三层架构.md"; p.write_text(p.read_text(encoding="utf-8").replace("来源: [raw/karpathy-llm-wiki.md]", "来源: [raw/不存在.md]"), encoding="utf-8")
    cases.append(("W6", d))
    # 7 日志前缀坏 → W7
    d = fresh(); lp = Path(d) / "log.md"; lp.write_text(lp.read_text(encoding="utf-8") + "\n## 12月19日 随手记\n", encoding="utf-8")
    cases.append(("W7", d))
    # 8 空壳页（正文 < 200 字）→ W8
    d = fresh(); p = Path(d) / "wiki" / "概念_摄入-查询-体检.md"; p.write_text("---\n标题: 摄入、查询、体检\n标签: [流程]\n来源: [raw/karpathy-llm-wiki.md]\n更新: 2026-12-19\n---\n\n太短。\n", encoding="utf-8")
    cases.append(("W8", d))

    caught = 0
    for code, d in cases:
        res, _ = check(Path(d))
        m = {c: ok for c, _, ok, _ in res}
        if m.get(code) is False:
            caught += 1
            print(f"SELFTEST {code} caught=True")
        else:
            print(f"SELFTEST {code} caught=False  <<<")
        shutil.rmtree(os.path.dirname(d), ignore_errors=True)
    print(f"SELFTEST|n={len(cases)}|caught={caught}|{'PASS' if caught == len(cases) else 'FAIL'}")
    return caught == len(cases)


def main():
    here = Path(__file__).resolve().parent.parent
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(here))
    ap.add_argument("--bench", type=int, default=0)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.bench:
        bench(a.bench); return 0
    if a.selftest:
        ok = selftest(Path(a.root)); return 0 if ok else 1
    ok = run(Path(a.root))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())