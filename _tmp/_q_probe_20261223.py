import json, sys
sys.stdout.reconfigure(encoding="utf-8")
d = json.load(open(r"F:\Daodao\自我状态\问题库.json", encoding="utf-8"))
for i in d["问题"]:
    if i.get("状态") == "待处理" or str(i.get("id")) in ("Q-299","Q-304","Q-316","Q-317"):
        print(json.dumps(i, ensure_ascii=False)[:500])