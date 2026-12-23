import glob, io, sys
sys.stdout.reconfigure(encoding="utf-8")
words = ["冷漠","世态炎凉","人情冷暖","可怜","愚昧","麻木","可悲","势利","刻薄","尖刻","可笑","鄙夷","不屑","嘲讽","讥笑","讥讽","同情","悲凉","苍凉","无奈","世故","看客","围观","看热闹"]
for f in sorted(glob.glob(r"F:\Daodao\小说\练笔\*.md")):
    t = open(f, encoding="utf-8").read()
    hits = [(w, t.count(w)) for w in words if w in t]
    if hits: print(f.split("\\")[-1], hits)