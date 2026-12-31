# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-31 | 内存优化轮：可复跑的内存体检判据（7 项实算，只读不改）
r"""内存体检判据（只读，可反复跑；全部数字当场实算，不读历史记录）。

七项口径：
  M1 物理内存可用率 = available / total >= 25%       —— 防止「内存又被塞满」
  M2 提交（物理+页面文件）使用率 <= 75%                —— GlobalMemoryStatusEx，防重度换页
  M3 可回收后台（PhoneExperienceHost / IAStorIcon / LPSmc）全部不在运行 —— 内存清理.py 的成果
  M4 单进程最大工作集 <= 600 MB                        —— 防失控进程
  M5 豆包（Doubao.exe）合计工作集 <= 2600 MB 且进程数 <= 22 —— 本机最大头（Q-006），超了说明开太多页/泄漏
  M6 「道」恰好 1 个进程，WS <= 64 MB、私有 <= 220 MB   —— 桌面分身自己的内存不让它涨
  M7 页面文件使用率 <= 50%                             —— psutil.swap_memory（Windows=页面文件）

用法：
  E:\Python313\python.exe -X utf8 F:\Daodao\tools\体检\内存判据.py
尾行：MEMCHK|checks=7|pass=N|fail=M|PASS/FAIL|avail=...|commit=...|maxproc=...|doubao=...|dao=...|swap=...
配套清理：F:\Daodao\tools\体检\内存清理.py
"""
import ctypes, sys
from ctypes import wintypes
import psutil

MIN_AVAIL_PCT = 0.25
MAX_COMMIT_PCT = 0.75
MAX_PROC_MB = 600
MAX_DOUBAO_MB = 2600
MAX_DOUBAO_N = 22
DAO_MAX_WS_MB = 64
DAO_MAX_PRIV_MB = 220
MAX_SWAP_PCT = 50.0
WHITELIST = ["PhoneExperienceHost.exe", "IAStorIcon.exe", "LPSmc.exe"]


class MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [("dwLength", wintypes.DWORD), ("dwMemoryLoad", wintypes.DWORD),
                ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]


def commit_stats():
    st = MEMORYSTATUSEX()
    st.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(st))
    total = st.ullTotalPageFile
    used = total - st.ullAvailPageFile
    return used / 1048576.0, total / 1048576.0


def main():
    vm = psutil.virtual_memory()
    avail_mb = vm.available / 1048576.0
    total_mb = vm.total / 1048576.0
    avail_pct = vm.available / float(vm.total)

    cu, ct = commit_stats()
    commit_pct = cu / float(ct) if ct else 0.0

    procs = []
    for p in psutil.process_iter(["pid", "name", "memory_info"]):
        try:
            mi = p.info.get("memory_info")
            nm = p.info.get("name") or ""
            if mi is not None:
                priv = getattr(mi, "private", None) or getattr(mi, "pagefile", 0) or 0
                procs.append({"pid": p.info["pid"], "name": nm, "nm": nm.lower(),
                              "ws": mi.rss / 1048576.0, "priv": priv / 1048576.0})
        except (psutil.Error, OSError):
            continue
    maxp = max(procs, key=lambda x: x["ws"]) if procs else {"name": "-", "ws": 0}
    names = {x["nm"] for x in procs}
    doubao = [x for x in procs if x["nm"] == "doubao.exe"]
    doubao_mb = sum(x["ws"] for x in doubao)
    daos = [x for x in procs if x["nm"] == "道.exe"]
    dao_ws = sum(x["ws"] for x in daos)
    dao_priv = sum(x["priv"] for x in daos)
    sm = psutil.swap_memory()

    res = []
    res.append(("M1_avail>=25%", avail_pct >= MIN_AVAIL_PCT,
                "%.0f/%.0fMB=%.1f%%" % (avail_mb, total_mb, avail_pct * 100)))
    res.append(("M2_commit<=75%", commit_pct <= MAX_COMMIT_PCT,
                "%.0f/%.0fMB=%.1f%%" % (cu, ct, commit_pct * 100)))
    alive = [w for w in WHITELIST if w.lower() in names]
    res.append(("M3_no_reclaimable", len(alive) == 0, ("alive=" + ",".join(alive)) if alive else "none"))
    res.append(("M4_maxproc<=600MB", maxp["ws"] <= MAX_PROC_MB, "%s:%.0fMB" % (maxp["name"], maxp["ws"])))
    res.append(("M5_doubao<=2600MB", (doubao_mb <= MAX_DOUBAO_MB and len(doubao) <= MAX_DOUBAO_N),
                "n=%d ws=%.0fMB" % (len(doubao), doubao_mb)))
    res.append(("M6_dao_1proc_64MB", (len(daos) == 1 and dao_ws <= DAO_MAX_WS_MB and dao_priv <= DAO_MAX_PRIV_MB),
                "n=%d ws=%.0fMB priv=%.0fMB" % (len(daos), dao_ws, dao_priv)))
    res.append(("M7_swap<=50%", sm.percent <= MAX_SWAP_PCT, "%.1f%%" % sm.percent))

    for k, ok, v in res:
        print("%-24s %s  %s" % (k, "PASS" if ok else "FAIL", v))
    pc = sum(1 for _, ok, _ in res if ok)
    allok = pc == len(res)
    print("MEMCHK|checks=%d|pass=%d|fail=%d|%s|avail=%.0f/%.0fMB(%.1f%%)|commit=%.1f%%|maxproc=%s:%.0fMB|doubao=%d:%.0fMB|dao=%d:%.0fMB/%.0fMB|swap=%.1f%%" % (
        len(res), pc, len(res) - pc, "PASS" if allok else "FAIL", avail_mb, total_mb, avail_pct * 100,
        commit_pct * 100, maxp["name"], maxp["ws"], len(doubao), doubao_mb, len(daos), dao_ws, dao_priv, sm.percent))
    return 0 if allok else 1


if __name__ == "__main__":
    sys.exit(main())
