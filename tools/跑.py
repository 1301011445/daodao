# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-18 第37类：长任务统一后台跑，解决「直接调用就超时」
"""跑.py — 任何长脚本都从这里进，别再让调用方干等。

为什么有这个：daily_sync.ps1 / check_and_feed.ps1 / git 推送在这台机器上
直接调用经常把调用方拖到超时，但同一脚本后台跑 8-25 秒就好。以前每回都要
人肉「Start-Process + 睡一会 + 读日志」，现在收成一个入口。

用法：
    python -X utf8 跑.py <脚本路径> [参数...] [--timeout 秒] [--tail 行数] [--tag 名字]

行为：
- .py 用当前解释器跑，.ps1 用 Windows PowerShell 全路径跑（本机 PATH 缺 System32）
- 标准输出/错误一起落到 F:\\Daodao\\日志\\跑_<tag>_<时间>.log
- 到点没结束就杀进程树，报 TIMEOUT，退出码 124
- 结束时打印末若干行 + 一行机器可读结论：RUN|tag=..|exit=..|sec=..|log=..
"""
import io
import os
import subprocess
import sys
import time
import datetime

ROOT = r"F:\Daodao"
LOGDIR = os.path.join(ROOT, "日志")
PS = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"),
                  "System32", "WindowsPowerShell", "v1.0", "powershell.exe")


def parse(argv):
    args, timeout, tail, tag = [], 300.0, 25, ""
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--timeout":
            i += 1
            timeout = float(argv[i])
        elif a == "--tail":
            i += 1
            tail = int(argv[i])
        elif a == "--tag":
            i += 1
            tag = argv[i]
        else:
            args.append(a)
        i += 1
    return args, timeout, tail, tag


def main(argv):
    args, timeout, tail, tag = parse(argv)
    if not args:
        print("USAGE: python -X utf8 跑.py <script.py|script.ps1> [args] [--timeout 300] [--tail 25] [--tag 名字]")
        return 2
    target = args[0]
    if not os.path.exists(target):
        print("RUN|exit=2|err=脚本不存在:%s" % target)
        return 2
    if not tag:
        tag = os.path.splitext(os.path.basename(target))[0]
    os.makedirs(LOGDIR, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    log = os.path.join(LOGDIR, "跑_%s_%s.log" % (tag, stamp))

    ext = os.path.splitext(target)[1].lower()
    if ext == ".ps1":
        cmd = [PS, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", target] + args[1:]
    elif ext == ".py":
        cmd = [sys.executable, "-X", "utf8", target] + args[1:]
    else:
        cmd = [target] + args[1:]

    t0 = time.time()
    f = io.open(log, "w", encoding="utf-8", errors="replace")
    kwargs = {}
    if os.name == "nt":
        kwargs["creationflags"] = 0x00000200   # CREATE_NEW_PROCESS_GROUP，便于整组杀
    p = subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT, **kwargs)
    timed_out = False
    while p.poll() is None:
        if time.time() - t0 > timeout:
            timed_out = True
            try:
                if os.name == "nt":
                    subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)],
                                   capture_output=True)
                else:
                    p.kill()
            except Exception:
                pass
            break
        time.sleep(0.2)
    rc = p.poll()
    sec = round(time.time() - t0, 1)
    f.close()

    try:
        lines = io.open(log, encoding="utf-8", errors="replace").read().splitlines()
    except Exception:
        lines = []
    for ln in lines[-tail:]:
        print(ln)
    if timed_out:
        print("RUN|tag=%s|exit=124|TIMEOUT|sec=%.1f|log=%s" % (tag, sec, log))
        return 124
    print("RUN|tag=%s|exit=%s|sec=%.1f|log=%s" % (tag, rc, sec, log))
    return 0 if rc == 0 else (rc if isinstance(rc, int) else 1)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))