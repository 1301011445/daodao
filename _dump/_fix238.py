# -*- coding: utf-8 -*-
import json, io
p=r"F:\Daodao\自我状态\版本账本.json"
b=json.load(io.open(p,encoding="utf-8"))
b["真用"]={"电脑":{"版本":238,"最后":"2026-12-15","证据":"v2.38 安装包已替换并跑通 /ping 与两页自检"},
          "手机":{"版本":222,"最后":"2026-12-12","备注":"Q-007 需插 USB 开安全调试后 adb install -r"}}
io.open(p,"w",encoding="utf-8").write(json.dumps(b,ensure_ascii=False,indent=2))
print("REPAIRED")
