# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-18 第37类：每日例行检查一条命令跑完
"""每日自动化.py — 把每天必跑的那一串收成一条命令。

以前这些是一步一步手敲：同步 → 自检 → 口型判据 → 召回判据 → 版本机制，
每步都可能超时，超了就得人肉重来。现在：
    python -X utf8 每日自动化.py            # 全跑
    python -X utf8 每日自动化.py --fast     # 只跑不重编不重打的快项（演练用）

输出：
- F:\\Daodao\\日志\\每日_<日期>.log        每步的原始日志
- F:\\Daodao\\能力检查\\每日自动跑_<日期>.md  一张表：步骤 / 耗时 / 结论 / 关键数字
- 末行机器可读：DAILY_AUTO|date=..|steps=..|pass=..|fail=..|skip=..|sec=..
任何 REQUIRED 步骤失败，退出码 1。
"""
import datetime
import io
import os
import re
import subprocess
import sys
import time

ROOT = r"F:\Daodao"
TOOLS = os.path.join(ROOT, "tools")
LOG = os.path.join(ROOT, "日志")
AUTO_DIR = os.path.join(ROOT, "能力检查")
PY = sys.executable
RUNNER = os.path.join(TOOLS, "跑.py")

# (名字, 脚本, 是否必需, 超时秒, 结论判据的正则)
STEPS = [
    ("同步与打包", os.path.join(TOOLS, "daily_sync.ps1"), False, 240,
     r"同一版|重打|BUILD_OK|无需改动"),
    ("自检", os.path.join(TOOLS, "自检.py"), True, 240, r"失败 0|, 0 \u4e2a"),
    ("口型包络", os.path.join(TOOLS, "语音", "口型包络判据.py"), True, 120, r"\|PASS\|?"),
    ("口型帧率", os.path.join(TOOLS, "语音", "口型帧率判据.py"), True, 120, r"\|PASS\|"),
    ("口型平滑", os.path.join(TOOLS, "语音", "口型平滑判据.py"), True, 120, r"\|PASS\|"),
    ("口型同步", os.path.join(TOOLS, "语音", "口型同步判据.py"), True, 120, r"\|PASS\|"),
    ("口型容差", os.path.join(TOOLS, "语音", "口型容差判据.py"), True, 120, r"\|PASS\|"),
    ("手机口型", os.path.join(TOOLS, "语音", "手机口型判据.py"), True, 120, r"\|PASS\|"),
    ("记忆召回", os.path.join(TOOLS, "对话", "记忆召回判据.py"), False, 120, r"\|PASS\|"),
    ("版本机制", os.path.join(TOOLS, "版本机制.py"), False, 120, r"一致|不一致"),
]

FAST_SKIP = {"同步与打包", "记忆召回"}


def run_step(name, script, timeout):
    cmd = [PY, "-X", "utf8", RUNNER, script, "--timeout", str(timeout), "--tail", "400", "--tag", name]
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=timeout + 60)
    out = (p.stdout or "") + (p.stderr or "")
    sec = round(time.time() - t0, 1)
    m = re.search(r"RUN\|tag=([^|]+)\|exit=(\d+)(\|TIMEOUT)?\|sec=([\d.]+)\|log=(.+)$", out, re.M)
    if not m:
        return out, "ERR", sec, ""
    code = int(m.group(2))
    logp = m.group(5).strip()
    if code == 124:
        return out, "TIMEOUT", sec, logp
    if code != 0:
        return out, "FAIL", sec, logp
    return out, "OK", sec, logp


def key_line(out, pattern):
    hits = [ln for ln in out.splitlines() if re.search(pattern, ln)]
    if hits:
        return hits[-1].strip()
    # 没有命中判据串就退回最后一行有信息量的输出，别在报告里留空行看不出所以然
    body = [ln.strip() for ln in out.splitlines() if ln.strip() and not ln.startswith("RUN|")]
    return body[-1] if body else "（无标准输出，见日志）"


def main(argv):
    fast = "--fast" in argv
    today = datetime.date.today().strftime("%Y-%m-%d")
    os.makedirs(LOG, exist_ok=True)
    os.makedirs(AUTO_DIR, exist_ok=True)
    t_all = time.time()
    rows = []
    npass = nfail = nskip = 0

    for name, script, required, timeout, pat in STEPS:
        if fast and name in FAST_SKIP:
            rows.append((name, "SKIP", 0.0, "fast 模式跳过", ""))
            nskip += 1
            continue
        if not os.path.exists(script):
            rows.append((name, "MISS", 0.0, "脚本不存在:" + script, ""))
            nfail += 1 if required else 0
            continue
        out, verdict, sec, logp = run_step(name, script, timeout)
        key = key_line(out, pat) or key_line(out, r"\|n=\d+\|") or ""
        if name == "版本机制" and "不一致" in key:
            verdict = "WARN"   # 版本不一致要人拍板装包，不算自动跑失败，但要标出来
        rows.append((name, verdict, sec, key[:160], logp))
        if verdict == "OK":
            npass += 1
        elif verdict == "WARN":
            nskip += 1
        elif verdict == "TIMEOUT" or verdict == "FAIL" or verdict == "MISS":
            if required:
                nfail += 1
        else:
            nfail += 1 if required else 0

    total = round(time.time() - t_all, 1)
    md = io.StringIO()
    md.write("## %s 每日自动跑（%s）\n\n" % (today, "fast 演练" if fast else "全量"))
    md.write("| 步骤 | 结论 | 耗时s | 关键行 |\n|---|---|---|---|\n")
    for name, verdict, sec, key, _ in rows:
        md.write("| %s | %s | %.1f | %s |\n" % (name, verdict, sec, key.replace("|", "/")))
    md.write("\n合计 %d 步，通过 %d，失败 %d，跳过 %d，总耗时 %.1f 秒。\n" % (
        len(rows), npass, nfail, nskip, total))
    md.write("\n汇总行：%s｜每日自动跑 通过%d/失败%d/跳过%d｜总耗时%.1f秒｜下一步先看失败项\n" % (
        today, npass, nfail, nskip, total))
    rep = os.path.join(AUTO_DIR, "每日自动跑_%s.md" % today)
    old = io.open(rep, encoding="utf-8").read() if os.path.exists(rep) else ""
    io.open(rep, "w", encoding="utf-8").write(old + ("\n" if old else "") + md.getvalue())

    for name, verdict, sec, key, _ in rows:
        print("%-6s %-8s %5.1fs  %s" % (verdict, name, sec, key[:100]))
    print("DAILY_AUTO|date=%s|steps=%d|pass=%d|fail=%d|skip=%d|sec=%.1f|report=%s" % (
        today, len(rows), npass, nfail, nskip, total, rep))
    return 0 if nfail == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))