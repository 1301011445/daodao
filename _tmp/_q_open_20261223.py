import json, collections, sys
sys.stdout.reconfigure(encoding="utf-8")
d = json.load(open(r"F:\Daodao\自我状态\问题库.json", encoding="utf-8"))
items = d["问题"]
print("status:", dict(collections.Counter(i.get("状态","?") for i in items)))
print("severity:", dict(collections.Counter(i.get("严重度","?") for i in items)))
op = [i for i in items if i.get("状态") == "open"]
print("open", len(op))
print("open severity:", dict(collections.Counter(i.get("严重度","?") for i in op)))
print("---- open (P1 first, then recent) ----")
order = {"P1":0,"P2":1,"P3":2}
for i in sorted(op, key=lambda x:(order.get(x.get("严重度"),9), -len(x.get("发现时间","")), x.get("发现时间",""))):
    print(f'{i.get("id")}|{i.get("严重度")}|{i.get("发现时间")}|{i.get("标题")}|{i.get("来源","")[:60]}')