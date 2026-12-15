# -*- coding: utf-8 -*-
import json, io, os
p1=r"F:\Daodao\自我状态\版本使用.json"
p2=r"F:\Daodao\自我状态\版本账本.json"
d=json.load(io.open(p1,encoding="utf-8"))
d["版本"]["238"]={"立项":"2026-12-15","目标":3,"项":[
 {"项":"骨架连续判据 sp12 转 PASS","验证":"2026-12-15","证据":"BONECONT|sp=14|pass=10|fail=4；sp12 起伏2.1% 峰2谷2 分开8帧 脚横跳1.8%"},
 {"项":"双端 v2.38 包体与签名","验证":"2026-12-15","证据":"道.exe 46581760B res=296；道.apk 68133132B apksigner exit=0 (SHA-256 2f917342…)"},
 {"项":"两页线上 238 与形象评审不回归","验证":"2026-12-15","证据":"data-ver=238 / 版本2.38 均 finished；IMG10 10/10 PASS，A9 渲染图龄0.1天"}]}
io.open(p1,"w",encoding="utf-8").write(json.dumps(d,ensure_ascii=False,indent=2))
b=json.load(io.open(p2,encoding="utf-8"))
b.setdefault("versions",{})["238"]={"date":"2026-12-15","note":"骨架分腿重烘焙：sp12 八帧走路按骨链重做 + 判据新增道具岛诊断项","真用":"电脑 238 / 手机 222"}
io.open(p2,"w",encoding="utf-8").write(json.dumps(b,ensure_ascii=False,indent=2))
print("OK 238 registered")
