# -*- coding: utf-8 -*-
"""v1.7 回归：对 21 篇旧稿 + 新稿《晚桂》逐篇跑 小说练笔判据.py，汇总 NOVELW 末行与 W14 行。"""
import io, subprocess, sys, os

PY = r"E:\Python313\python.exe"
JUDGE = r"F:\Daodao\tools\创作\小说练笔判据.py"
DIR = r"F:\Daodao\小说\练笔"
MAP = {
    "2026-12-07_铁掌.md": "铁掌", "2026-12-11_空筐.md": "竹筐", "2026-12-13_灯芯.md": "灯芯",
    "2026-12-15_笑窝.md": "笑窝", "2026-12-16_顶针.md": "顶针", "2026-12-17_秤.md": "秤",
    "2026-12-17_白围腰.md": "围腰", "2026-12-17_够花.md": "烟", "2026-12-17_车还没来呢.md": "票剪",
    "2026-12-17_再洗一遍.md": "衬衫", "2026-12-17_叫云姐.md": "剪子", "2026-12-18_缸印.md": "缸",
    "2026-12-19_晒三遍.md": "蓝布", "2026-12-20_弹花.md": "棉胎", "2026-12-20_补伞.md": "伞",
    "2026-12-21_百家衣.md": "百家衣", "2026-12-22_两角钱.md": "信", "2026-12-23_停摆.md": "钟",
    "2026-12-24_推子.md": "推子", "2026-12-25_箍桶.md": "木桶", "2026-12-26_窗还亮着.md": "窗",
    "2026-12-31_晚桂.md": "桂花",
}
out = []
npass = nfail = 0
for fn in sorted(MAP):
    p = os.path.join(DIR, fn)
    r = subprocess.run([PY, "-X", "utf8", JUDGE, "--file", p, "--image", MAP[fn]],
                       capture_output=True, text=True, encoding="utf-8")
    lines = r.stdout.splitlines()
    last = lines[-1] if lines else "(no output)"
    w14 = [l.strip() for l in lines if "W14" in l]
    fails = [l.strip() for l in lines if l.strip().startswith("FAIL:")]
    if "|PASS" in last:
        npass += 1
    else:
        nfail += 1
    out.append("%s | img=%s | %s | %s" % (fn, MAP[fn], last, " / ".join(w14)))
    for f in fails:
        out.append("    " + f)
out.append("SUMMARY|total=%d|pass=%d|fail=%d" % (npass + nfail, npass, nfail))
txt = "\n".join(out)
io.open(r"F:\Daodao\学习归档\练笔_判据v17回归_20261231.txt", "w", encoding="utf-8", newline="\n").write(txt + "\n")
print(txt)
