# -*- coding: utf-8 -*-
"""临时：W14 干跑——对旧稿与《晚桂》做「核心意象段不得出现心理直说词」检查。"""
import io, os, re, sys

PSY_W = ["喜欢", "舍不得", "难过", "想念", "心疼", "伤心", "高兴", "开心", "害怕", "担心",
         "盼望", "希望", "委屈", "心酸", "牵挂", "记挂", "思念", "难受", "失落", "期待", "惦记"]

led = io.open(r"F:\Daodao\小说\练笔台账.md", encoding="utf-8").read()
cur_title, cur_img = None, None
pairs = []
for line in led.splitlines():
    if line.startswith("## "):
        cur_title = line[3:].strip()
    m = re.search(r"--image\s+([^\s，,；;）)]+)", line)
    if m and cur_title:
        pairs.append((cur_title, m.group(1)))
        cur_title = None
print("parsed", len(pairs))
for t, img in pairs:
    print("  ", t, "->", img)

# 手工补：用文件名映射（按标题里的书名匹配文件）
files = sorted(f for f in os.listdir(r"F:\Daodao\小说\练笔") if f.endswith(".md"))
def find_file(title):
    m = re.search(r"《(.+?)》", title)
    key = m.group(1) if m else title.split()[-1]
    for f in files:
        if key in f:
            return f
    return None

print("\n=== W14 dry-run ===")
for t, img in pairs:
    f = find_file(t)
    if not f:
        print("  ?? no file:", t); continue
    rows = [l.strip() for l in io.open(os.path.join(r"F:\Daodao\小说\练笔", f), encoding="utf-8") if l.strip() and not l.startswith("#")]
    hits = []
    for i, r in enumerate(rows, 1):
        if img in r:
            hw = [w for w in PSY_W if w in r]
            if hw:
                hits.append((i, hw, r[:24]))
    print("  %-28s img=%-6s rows=%2d hits=%d %s" % (f, img, len(rows), len(hits), hits[:3]))
