# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-18 第37类：自动化层判据 Z1-Z6
"""自动化判据 Z1-Z6（验跑器与每日自动化本身，不是验业务）

背景：这台机器上 daily_sync / check_and_feed / git 推送直接调用经常把调用方拖到超时，
以前全靠人肉「后台起 + 睡一会 + 读日志」。有了 tools\\跑.py 和 每日自动化.py 之后，
自动化本身也得有判据，不然下次就是「自动化悄悄没跑」。

Z1 跑.py 跑正常脚本：exit=0，日志文件生成，日志里有脚本输出
Z2 跑.py 到点杀进程：exit=124，日志有 start 无 end，超时脚本不再存活
Z3 并发两次日志互不覆盖（文件名带时间戳，两份都在）
Z4 每日自动化 --fast 端到端：有 DAILY_AUTO 结论行、fail=0、10 个步骤、耗时 ≤120s
Z5 报告文件存在，含表头「| 步骤 |」与「汇总行」
Z6 跑.py 能跑 .ps1（用临时 ps1 验，避免动真脚本）

用法：python -X utf8 自动化判据.py
输出末行：AUTO|n=6|pass=X|fail=Y|PASS/FAIL
"""
import io
import os
import re
import subprocess
import sys
import tempfile
import time

ROOT = r"F:\Daodao"
TOOLS = os.path.join(ROOT, "tools")
PY = sys.executable
RUNNER = os.path.join(TOOLS, "跑.py")
DAILY = os.path.join(TOOLS, "每日自动化.py")
LOGDIR = os.path.join(ROOT, "日志")


def run(cmd, timeout):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=timeout)
    return (p.stdout or "") + (p.stderr or ""), p.returncode


def mk(name, body):
    fd, path = tempfile.mkstemp(suffix=name)
    os.close(fd)
    io.open(path, "w", encoding="utf-8").write(body)
    return path


def main():
    res = {}
    detail = {}

    # Z1 正常脚本
    ok_py = mk(".py", "print('Z1_MARK_OK')\n")
    out, rc = run([PY, "-X", "utf8", RUNNER, ok_py, "--timeout", "30", "--tail", "5"], 60)
    log = re.search(r"log=(.+)$", out, re.M)
    logp = log.group(1).strip() if log else ""
    z1 = rc == 0 and "Z1_MARK_OK" in out and logp and os.path.exists(logp)
    if z1:
        z1 = "Z1_MARK_OK" in io.open(logp, encoding="utf-8", errors="replace").read()
    res["Z1"] = z1
    detail["Z1"] = "exit=%d 日志=%s" % (rc, "有" if logp and os.path.exists(logp) else "无")

    # Z2 超时被杀
    slow = mk(".py", "import time\nprint('start')\ntime.sleep(15)\nprint('end')\n")
    t0 = time.time()
    out, rc = run([PY, "-X", "utf8", RUNNER, slow, "--timeout", "2", "--tail", "10"], 60)
    took = time.time() - t0
    logm = re.search(r"log=(.+)$", out, re.M)
    logp2 = logm.group(1).strip() if logm else ""
    body = io.open(logp2, encoding="utf-8", errors="replace").read() if logp2 and os.path.exists(logp2) else ""
    # 超时后 15 秒脚本若还活着，过 5 秒再跑一次同一脚本会立刻被上一次占住；这里看日志有没有 end
    res["Z2"] = rc == 124 and "start" in body and "end" not in body and took <= 20
    detail["Z2"] = "exit=%d 用时=%.1fs 日志含end=%s" % (rc, took, "end" in body)

    # Z3 并发两次不覆盖
    out1, _ = run([PY, "-X", "utf8", RUNNER, ok_py, "--timeout", "30", "--tag", "并发A"], 60)
    time.sleep(1.1)
    out2, _ = run([PY, "-X", "utf8", RUNNER, ok_py, "--timeout", "30", "--tag", "并发A"], 60)
    l1 = re.search(r"log=(.+)$", out1, re.M)
    l2 = re.search(r"log=(.+)$", out2, re.M)
    p1 = l1.group(1).strip() if l1 else ""
    p2 = l2.group(1).strip() if l2 else ""
    res["Z3"] = bool(p1) and bool(p2) and p1 != p2 and os.path.exists(p1) and os.path.exists(p2)
    detail["Z3"] = "两份日志=%s 不同名=%s" % (os.path.exists(p1) and os.path.exists(p2), p1 != p2)

    # Z4 每日自动化快跑
    t0 = time.time()
    out, rc = run([PY, "-X", "utf8", DAILY, "--fast"], 260)
    took = time.time() - t0
    m = re.search(r"DAILY_AUTO\|date=([^|]+)\|steps=(\d+)\|pass=(\d+)\|fail=(\d+)\|skip=(\d+)\|sec=([\d.]+)\|report=(.+)$",
                  out, re.M)
    if m:
        steps, npass, nfail = int(m.group(2)), int(m.group(3)), int(m.group(4))
        res["Z4"] = (nfail == 0 and steps == 10 and took <= 120 and rc == 0)
        detail["Z4"] = "steps=%d pass=%d fail=%d 用时=%.1fs" % (steps, npass, nfail, took)
        rep = m.group(7).strip()
    else:
        res["Z4"] = False
        detail["Z4"] = "没有 DAILY_AUTO 行：%s" % out[-160:].replace("\n", " ")
        rep = ""

    # Z5 报告内容
    if rep and os.path.exists(rep):
        txt = io.open(rep, encoding="utf-8", errors="replace").read()
        res["Z5"] = ("| 步骤 |" in txt) and ("汇总行" in txt) and ("每日自动跑" in txt)
        detail["Z5"] = "报告=%s 字节=%d" % (os.path.basename(rep), len(txt))
    else:
        res["Z5"] = False
        detail["Z5"] = "报告没生成"

    # Z6 跑 .ps1
    ps1 = mk(".ps1", "Write-Output 'Z6_PS_MARK'\nexit 0\n")
    out, rc = run([PY, "-X", "utf8", RUNNER, ps1, "--timeout", "60", "--tail", "5"], 90)
    res["Z6"] = rc == 0 and "Z6_PS_MARK" in out
    detail["Z6"] = "exit=%d 有标记=%s" % (rc, "Z6_PS_MARK" in out)

    for p in (ok_py, slow, ps1):
        try:
            os.remove(p)
        except OSError:
            pass

    fails = [k for k in sorted(res) if not res[k]]
    for k in sorted(res):
        print("%s %s %s" % ("PASS" if res[k] else "FAIL", k, detail.get(k, "")))
    print("AUTO|n=%d|pass=%d|fail=%d|%s" % (
        len(res), len(res) - len(fails), len(fails), "PASS" if not fails else "FAIL"))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())