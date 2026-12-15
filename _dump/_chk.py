# -*- coding: utf-8 -*-
import json, io
p=r"F:\Daodao\自我状态\版本账本.json"
b=json.load(io.open(p,encoding="utf-8"))
print(json.dumps(b["真用"],ensure_ascii=False)[:300])
print(json.dumps(b["已结算"],ensure_ascii=False)[:200])
