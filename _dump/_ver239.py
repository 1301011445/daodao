# -*- coding: utf-8 -*-
import json, io
p=r"F:\Daodao\自我状态\版本使用.json"
d=json.load(io.open(p,encoding="utf-8"))
d["版本"]["239"]={"立项":"2026-12-15","目标":3,"项":[
 {"项":"手机端 10 号步幅登记对齐实测","验证":"2026-12-15","证据":"WALKSLIP|checks=7|pass=7|fail=0|PASS；10号 步幅0.0950 vs 实测9.50%；步频 2.45→0.95 循环/秒"},
 {"项":"多线程并行判据可用","验证":"2026-12-15","证据":"PARALLEL|judges=8|ms=1967|speedup=4.04（串行 7943ms）"},
 {"项":"双端 v2.39 与两页上线","验证":"2026-12-15","证据":"exe 46581760B / apk 70689187B 验签exit=0；清单 7719362788582821065、落地 7719362814377200661 均 finished，线上 data-ver=239"}]}
io.open(p,"w",encoding="utf-8").write(json.dumps(d,ensure_ascii=False,indent=2))

p2=r"F:\Daodao\自我状态\版本账本.json"
b=json.load(io.open(p2,encoding="utf-8"))
if not any(v.get("ver")==239 for v in b["versions"]):
    b["versions"].append({"ver":239,"versionName":"2.39","date":"2026-12-15 11:08",
      "内容":"动作优化：手机端 WALK_STRIDE 10号 0.0368→0.0950（对齐实测9.50%），步频 2.45→0.95 循环/秒；新增 tools\\并行\\并行判据.py（8条并发 x4.04）与 多模型诊断.py（三模型共识）",
      "三项真验":{"手机滑步":"WALKSLIP|checks=7|pass=7|fail=0|PASS",
                 "并行加速":"PARALLEL|judges=8|ms=1967|speedup=4.04",
                 "两页上线":"清单 7719362788582821065 / 落地 7719362814377200661 finished，线上 239"}})
b["真用"]={"电脑":{"版本":239,"最后":"2026-12-15","证据":"v2.39 已替换并跑通 /ping=239 与两页自检"},
          "手机":{"版本":222,"最后":"2026-12-12","备注":"Q-007 需插 USB 开安全调试后 adb install -r"}}
io.open(p2,"w",encoding="utf-8").write(json.dumps(b,ensure_ascii=False,indent=2))
print("OK 239")
