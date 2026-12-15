# -*- coding: utf-8 -*-
import json, io
p=r"F:\Daodao\自我状态\版本使用.json"
d=json.load(io.open(p,encoding="utf-8"))
d["版本"]["240"]={"立项":"2026-12-15","目标":3,"项":[
 {"项":"骑乘落蹄穿地与接地修复","验证":"2026-12-15","证据":"RIDEWALK|checks=5|pass=5|fail=0|PASS（改前 1/5：穿透+4px、接地0%、抬升204px、相关0.43；改后 穿透+2、接地38%、抬升16、相关0.97）"},
 {"项":"双端 v2.40 与两页上线","验证":"2026-12-15","证据":"exe 46581760B / apk 71967214B 验签 exit=0；清单 7719365590238448818、落地 7719365609565621553 均 finished"},
 {"项":"并行判据结论解析修正","验证":"2026-12-15","证据":"PARALLEL|judges=8|pass=5|fail=3|ms=2212|speedup=4.03|PASS"}]}
io.open(p,"w",encoding="utf-8").write(json.dumps(d,ensure_ascii=False,indent=2))

p2=r"F:\Daodao\自我状态\版本账本.json"
b=json.load(io.open(p2,encoding="utf-8"))
if not any(v.get("ver")==240 for v in b["versions"]):
    b["versions"].append({"ver":240,"versionName":"2.40","date":"2026-12-15 11:35",
      "内容":"骑乘动作修复：落蹄下压只走压扁不走位移(shockR*0.30→0)、俯仰4.6°→2.4°、剪切4.2°→2.4°；并行判据结论解析改认末段词",
      "三项真验":{"骑乘判据":"RIDEWALK|checks=5|pass=5|fail=0|PASS",
                 "并行判据":"PARALLEL|judges=8|pass=5|fail=3|speedup=4.03|PASS",
                 "两页上线":"清单 7719365590238448818 / 落地 7719365609565621553 finished"}})
b["真用"]={"电脑":{"版本":240,"最后":"2026-12-15","证据":"v2.40 exe 已替换 + /ping 与两页自检"},
          "手机":{"版本":222,"最后":"2026-12-12","备注":"Q-007 需插 USB 开安全调试后 adb install -r"}}
io.open(p2,"w",encoding="utf-8").write(json.dumps(b,ensure_ascii=False,indent=2))
print("OK 240")
