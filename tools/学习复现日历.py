# -*- coding: utf-8 -*-
# 程序版本：v0.9 | 2026-12-31 | v0.8 修误报：parse_ledger_dates 切掉下一轮/下轮/待学之后的候选类号，第48类+1天误报消除，复现日历 0 FAIL
"""学习复现日历：按 1/3/7/21 天把学过的类别排进复现日，并核对有没有真复现过

数据来源：
  F:\\Daodao\\学习台账.txt      —— 每条以 [日期] 开头，正文里带「第N类」
  F:\\Daodao\\学习复现台账.txt  —— 复现记录，一行一条：日期|第N类|跑过的脚本|结论

判据：
  R1 每个已学类别都有首次学习日期（台账能解析出日期）
  R2 今天的到期项全部有复现记录（缺一条就是 FAIL）
  R3 复现记录里的脚本路径真实存在
  R4 复现间隔不早于应到日（提前跑不算）
"""
import os, re, sys, datetime

_ROOT = r"F:\Daodao" if os.path.isdir(r"F:\Daodao") else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(_ROOT, "学习台账.txt")
RECORD = os.path.join(_ROOT, "学习复现台账.txt")
TODAY = datetime.date.today()
OFFSETS = [1, 3, 7, 21]

def parse_ledger_dates():
    r"""按行解析：行首是日期（[2026-..]、2026-.. 或【2026-..】），取该行第一个「第N类」。
    返回 {类别: 该类的全部学习/复现轮日期集合}。
    2026-12-23 修 Q-315：原正则 `[^\n]*第(\d+)类` 是贪婪匹配，台账行尾「下一轮 第1类十五轮」
    会把第41/42/43类全记成第1类（只认出 16 类）；`[^\]]*` 还允许跨行读到别的行的类号。
    改为逐行解析后认出 35 类（1-11 / 14-19 / 22-26 / 31-43）。
    """
    text = open(LEDGER, encoding="utf-8").read()
    all_dates = {}
    for ln in text.split("\n"):
        md = re.match(r"\s*[\[【]?(20\d\d-\d\d-\d\d)", ln)
        if not md:
            continue
        # 2026-12-31（v0.8）：行尾「下一轮 第48类」只是候选/计划，不是已学；
        # 先切掉规划段再取第一个「第N类」，否则复现日历会把候选类误报成已学（12-30 补做轮误报第48类 +1天）。
        body = re.split(r"(?:下一轮|下轮|待学|下次|候选)[:：]?", ln, 1)[0]
        m = re.search(r"第(\d+)类", body)
        if not m:
            continue
        d = datetime.date.fromisoformat(md.group(1))
        n = int(m.group(1))
        all_dates.setdefault(n, set()).add(d)
    return all_dates

def parse_ledger():
    """每类首次学习日期 = 该类全部日期里最早的一天。"""
    all_dates = parse_ledger_dates()
    return {n: min(ds) for n, ds in all_dates.items() if ds}

def parse_record():
    rows = []
    if os.path.exists(RECORD):
        for line in open(RECORD, encoding="utf-8"):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split("|")
            if len(parts) >= 3:
                try:
                    rows.append((datetime.date.fromisoformat(parts[0].strip()),
                                 int(re.sub(r"[^0-9]", "", parts[1])) , parts[2].strip()))
                except Exception:
                    pass
    return rows

def main():
    first = parse_ledger()
    all_dates = parse_ledger_dates()
    recs = parse_record()
    print("已学类别 %d 个：%s" % (len(first), ",".join(str(k) for k in sorted(first))))
    fails = 0

    # R1
    if first:
        print("PASS | R1 每类有首次学习日期 | %d/%d" % (len(first), len(first)))
    else:
        print("FAIL | R1 台账解析不出类别")
        fails += 1

    # 到期表（只算今天及以前最近 1 天窗口，避免把陈年到期项都翻出来）
    due = []
    for n, d in sorted(first.items()):
        for off in OFFSETS:
            dd = d + datetime.timedelta(days=off)
            if TODAY - datetime.timedelta(days=3) <= dd <= TODAY:
                due.append((dd, n, off))
    due.sort()
    print("\n今天到期（含前 3 天补做窗口）：%d 项" % len(due))
    missing = []
    for dd, n, off in due:
        hit = [r for r in recs if r[0] >= dd and r[1] == n]
        state = "已复现(%s)" % hit[0][0] if hit else "没复现"
        print("  %s 第%d类 +%d天  %s" % (dd.isoformat(), n, off, state))
        if not hit:
            missing.append((dd, n, off))

    # R2
    if not missing:
        print("PASS | R2 到期项全部复现 | 缺 0")
    else:
        print("FAIL | R2 到期项全部复现 | 缺 %d：%s" % (len(missing), ",".join("第%d类+%d" % (n, off) for _, n, off in missing)))
        fails += 1

    # R3
    # 2026-11-22 修确定性：复现记录里写的是「脚本路径 + 参数」（如 ...\评审.py --frames），
    # 以前直接拿整串去 exists() 判，带参数就必然 FAIL，属于假失败。现在只取第一段路径。
    def script_path(cell):
        s = (cell or "").strip()
        if not s:
            return ""
        s = s.split(" ")[0].strip().strip('"')
        return s
    def _resolve(pth):
        if not pth:
            return ""
        if _ROOT != r"F:\Daodao":
            low = pth.replace("/", "\\")
            pre = "F:\\Daodao\\"
            if low.lower().startswith(pre.lower()):
                return os.path.join(_ROOT, *[x for x in low[len(pre):].split("\\") if x])
        return pth
    bad = [r for r in recs if script_path(r[2]) and not os.path.exists(_resolve(script_path(r[2])))]
    print(("PASS" if not bad else "FAIL") + " | R3 复现脚本存在 | 坏 %d/%d" % (len(bad), len(recs)))
    if bad:
        fails += 1
        for r in bad:
            print("    缺文件", script_path(r[2]))

    # R4
    # 2026-11-28 修口径：原来写的是「间隔必须正好落在 1/3/7/21」，于是补做（晚 1 天）
    # 被判成越界（17 条里有 8 条假 FAIL）。真实规矩是「不许提前、最多晚 3 天补做」。
    # 2026-12-23 修口径（随 Q-315）：锚点从「该类首次学习日」改为「该类任一轮学习日」。
    # 第1类学过十四轮、第35类八轮，复现记录（如 12-20 第1类）锚的是最近一轮而不是首轮 11-22；
    # 只认首轮会把真实复现判成越界（+28 天）。
    early = []
    for r in recs:
        ds = all_dates.get(r[1])
        if not ds:
            continue
        ok = False
        for d0 in ds:
            days = (r[0] - d0).days
            if days >= 1 and any(off <= days <= off + 3 for off in OFFSETS):
                ok = True
                break
        if not ok:
            early.append((r, None))
    print(("PASS" if not early else "FAIL") + " | R4 复现落在 1/3/7/21 天 | 越界 %d" % len(early))
    if early:
        fails += 1

    print("\n汇总：%d 项 FAIL" % fails)
    return 0 if fails == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
