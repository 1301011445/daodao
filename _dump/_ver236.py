# -*- coding: utf-8 -*-
import json, io
p=r"F:\Daodao\自我状态\版本账本.json"
d=json.load(io.open(p,encoding="utf-8"))
vs=d.setdefault("versions",[])
if not any(str(v.get("ver"))=="236" for v in vs):
    vs.append({
      "ver":236,"versionName":"2.36","date":"2026-12-15 09:16",
      "内容":"第22条语音/走路落地：TTS 长句放慢阈值 30→26 字；站走摆幅 4.6→5.0",
      "三项真验":{
        "exe 编译":"build_exe.ps1 BUILD_OK size=56950784 proc=1 res=296；/ping 回 OK|道|236|192.168.2.116|8848",
        "语速实测":"同一 27 字句 SAPI rate=0 7.22s / rate=-1 8.08s（+11.9%），证明长句已落进放慢档",
        "两页上线":"清单 release 7719333328834694346 finished；落地 7719333340574190867 finished；线上 data-ver=236、data-exe=p8fw4WbVal、data-apk=KkUps8yzMq",
        "手机端":"build.ps1 done；apksigner verify exit=0；包 64,872,297 B vc236；manifest versionCode=236 versionName=2.36"
      }})
    d["current"]=236
    d.setdefault("notes",{})["236"]="第22条语音/走路：TTS 长句阈值 30→26、站走摆幅 4.6→5.0；双端 2.36"
json.dump(d,io.open(p,"w",encoding="utf-8"),ensure_ascii=False,indent=2)
print("BENBEN_OK",[v.get("ver") for v in vs][-3:], d["current"])
p2=r"F:\Daodao\自我状态\版本使用.json"
d2=json.load(io.open(p2,encoding="utf-8"))
d2["236"]=["语速实测 rate=-1 8.08s vs 0 7.22s","/ping 236 在线","两页 finished data-ver=236","apk vc236 验签 exit=0"]
json.dump(d2,io.open(p2,"w",encoding="utf-8"),ensure_ascii=False,indent=2)
print("USAGE236",len(d2["236"]))