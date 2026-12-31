# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-31 | 内存优化轮：可复跑的内存清理（关白名单后台 + 非关键进程工作集回收 EmptyWorkingSet）
r"""内存清理（可复跑，安全可逆，不需要管理员）。

做两件事：
  1) 关掉白名单里的「可回收后台」——它们都由系统/服务按需再拉起，关掉不影响功能：
       PhoneExperienceHost 手机连接（Phone Link 后台）
       IAStorIcon         Intel Rapid Storage 托盘图标（RAID 服务本体不动）
       LPSmc              联想消息中心托盘（LPS message center）
     注：SearchApp（Windows 搜索面板）被结束 5 秒内就会被 svchost 拉起（实测 2026-12-31），
         杀不掉，只能靠第 2 步回收工作集（167MB -> 0MB）。
  2) 对非关键进程做一次工作集回收（psapi!EmptyWorkingSet）：页进待命列表，不落盘、按需软缺页回来。
     跳过：内核/关键系统进程、杀软、豆包本体(Doubao)、道(道.exe)、本脚本自身与 shell。

用法：
  E:\Python313\python.exe -X utf8 F:\Daodao\tools\体检\内存清理.py            # 真跑
  E:\Python313\python.exe -X utf8 F:\Daodao\tools\体检\内存清理.py --dry-run  # 只看看会动谁
输出末行：MEMCLEAN|killed=..|trimmed=..|ws_before=..|ws_after=..|avail_before=..|avail_after=..
配合判据：F:\Daodao\tools\体检\内存判据.py（MEMCHK|checks=7|...|PASS/FAIL）
"""
import ctypes, sys, os, time
from ctypes import wintypes
import psutil

WHITELIST = ["PhoneExperienceHost.exe", "IAStorIcon.exe", "LPSmc.exe"]
# SearchApp 被系统守护（杀后 5 秒内自动拉起），实测无益，改由第 2 步工作集回收处理

# 不回收工作集的（关键/易卡/正在用的）
SKIP_NAMES = {
    "system", "system idle process", "registry", "memory compression", "secure system",
    "smss.exe", "csrss.exe", "wininit.exe", "services.exe", "lsass.exe", "winlogon.exe",
    "fontdrvhost.exe", "dwm.exe",
    "doubao.exe", "道.exe", "msmpeng.exe", "nissrv.exe", "mpdefendercore",
    "defenderaifplatformhost.exe", "securityhealthservice.exe", "securityhealthsystray.exe",
    "python.exe", "pwsh.exe", "powershell.exe", "conhost.exe",
}
TRIM_MIN_WS_MB = 15  # 小于这个不值得动

PROCESS_SET_QUOTA = 0x0100
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
k32 = ctypes.WinDLL("kernel32", use_last_error=True)
k32.OpenProcess.restype = wintypes.HANDLE
k32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
k32.CloseHandle.argtypes = [wintypes.HANDLE]
try:
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    psapi.EmptyWorkingSet.argtypes = [wintypes.HANDLE]
    psapi.EmptyWorkingSet.restype = wintypes.BOOL
except OSError:
    psapi = None


def snap():
    vm = psutil.virtual_memory()
    total_ws = sum(p.memory_info().rss for p in psutil.process_iter(["name", "memory_info"]) if p.info["memory_info"])
    return {
        "avail_mb": vm.available / 1048576,
        "free_mb": vm.free / 1048576,
        "total_mb": vm.total / 1048576,
        "ws_mb": total_ws / 1048576,
        "procs": len(psutil.pids()),
    }


def kill_whitelist(dry):
    killed, back = [], []
    for p in psutil.process_iter(["pid", "name", "memory_info"]):
        nm = (p.info.get("name") or "")
        if nm.lower() in [w.lower() for w in WHITELIST]:
            ws = (p.info.get("memory_info").rss / 1048576) if p.info.get("memory_info") else 0
            killed.append("%s:%d:%.0fMB" % (nm, p.info["pid"], ws))
            if not dry:
                try:
                    p.kill()
                except psutil.Error:
                    pass
    if killed and not dry:
        time.sleep(1.5)
    return killed


def trim_ws(dry):
    if psapi is None:
        return 0, []
    trimmed, skipped = 0, []
    me = {os.getpid()}
    for p in psutil.process_iter(["pid", "name", "memory_info"]):
        try:
            pid = p.info["pid"]; nm = (p.info.get("name") or "").lower(); mi = p.info.get("memory_info")
            if pid in me or not mi:
                continue
            if nm in SKIP_NAMES or mi.rss < TRIM_MIN_WS_MB * 1048576:
                continue
            if dry:
                trimmed += 1
                continue
            h = k32.OpenProcess(PROCESS_SET_QUOTA | PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
            if not h:
                skipped.append(nm); continue
            ok = psapi.EmptyWorkingSet(h)
            k32.CloseHandle(h)
            if ok:
                trimmed += 1
            else:
                skipped.append(nm)
        except (psutil.Error, OSError):
            continue
    return trimmed, skipped


def main():
    dry = "--dry-run" in sys.argv
    b = snap()
    killed = kill_whitelist(dry)
    trimmed, skipped = trim_ws(dry)
    if not dry:
        time.sleep(1.0)
    a = snap()
    print("BEFORE avail=%.0fMB free=%.0fMB total=%.0fMB ws=%.0fMB procs=%d" % (b["avail_mb"], b["free_mb"], b["total_mb"], b["ws_mb"], b["procs"]))
    print("KILLED  " + (", ".join(killed) if killed else "(无)"))
    print("TRIMMED %d 个进程（跳过 %d：%s）" % (trimmed, len(skipped), ",".join(sorted(set(skipped))[:6]) or "-"))
    print("AFTER  avail=%.0fMB free=%.0fMB total=%.0fMB ws=%.0fMB procs=%d" % (a["avail_mb"], a["free_mb"], a["total_mb"], a["ws_mb"], a["procs"]))
    print("MEMCLEAN|killed=%d|trimmed=%d|ws_before=%.0f|ws_after=%.0f|avail_before=%.0f|avail_after=%.0f|dry=%s" % (
        len(killed), trimmed, b["ws_mb"], a["ws_mb"], b["avail_mb"], a["avail_mb"], dry))
    return 0


if __name__ == "__main__":
    sys.exit(main())
