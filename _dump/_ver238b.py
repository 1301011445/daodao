# -*- coding: utf-8 -*-
import json, io
p=r"F:\Daodao\自我状态\版本账本.json"
b=json.load(io.open(p,encoding="utf-8"))
if not any(v.get("ver")==238 for v in b["versions"]):
    b["versions"].append({
      "ver":238,"versionName":"2.38","date":"2026-12-15 10:5x",
      "内容":"骨架分腿重烘焙：12 号八帧走路按骨链(髋线分腿+两拍起伏)重做；骨架连续判据新增「道具岛」诊断项 C5；新增 tools\\形象\\骨架_v137_分腿.py 与 v136 逐角色参数",
      "三项真验":{
        "骨架判据复跑":"BONECONT|sp=14|pass=10|fail=4；sp12 起伏2.1% 峰2峰2谷2 分开8帧 脚横跳1.8%",
        "双端包体":"build_exe BUILD_OK size=46581760 proc=1 res=296；apk 68133132B apksigner exit=0",
        "两页上线":"清单 release 7719359053601082387 finished；落地 7719359208043384062 finished；线上 data-ver=238 / 版本2.38"}})
b["真用"]="电脑 238 / 手机 222"
io.open(p,"w",encoding="utf-8").write(json.dumps(b,ensure_ascii=False,indent=2))
print("APPENDED 238")
