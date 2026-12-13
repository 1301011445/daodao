import io, re
t = io.open(r"F:\Daodao\创作学习\原文\断魂枪_20261213.txt", encoding="utf-8").read()
ps = [p.strip() for p in t.split("\n") if p.strip()]
print("PARA|n=%d|min=%d|max=%d|mean=%.1f" % (len(ps), min(len(p) for p in ps), max(len(p) for p in ps), sum(len(p) for p in ps) / len(ps)))
has = [i for i, p in enumerate(ps) if "枪" in p]
print("QIANG|paras=%d/%d|first=%d|last=%d" % (len(has), len(ps), has[0] + 1, has[-1] + 1))
best = 0; bn = 0; run = 0
for i, p in enumerate(ps):
    run = 0 if "枪" in p else run + 1
    if run > best:
        best, bn = run, i
print("GAP|max_no_qiang=%d|ending_at_para=%d" % (best, bn + 1))
bs = re.findall(r"[“「]([^”」]{1,60})[”」]", t)
L = [len(x) for x in bs]
print("DIALOG|n=%d|mean=%.1f|max=%d|within12=%d" % (len(bs), sum(L) / len(L), max(L), sum(1 for x in L if x <= 12)))
objs = "褡裢 鼻烟壶 蓝布大衫 白蜡杆子 鱼鳞洒鞋 青洋绉裤 饽饽 辣饼子 大力丸 茶碗 八仙桌 石锁 大刀 单刀 大枪 楼鸽 缎子 铜钱 棺材".split()
c = {o: t.count(o) for o in objs}
print("OBJ|kinds=%d|hits=%s" % (sum(1 for v in c.values() if v > 0), ",".join("%s:%d" % (k, v) for k, v in c.items() if v)))
for w in ["不传", "早忘干净", "功夫早搁下了", "放了肉"]:
    print("KEY|%s=%d" % (w, t.count(w)))
