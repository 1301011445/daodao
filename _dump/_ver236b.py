import json, io
p=r"F:\Daodao\自我状态\版本账本.json"
d=json.load(io.open(p,encoding="utf-8"))
d.setdefault("真用",{})["电脑"]={"版本":"236","最后":"2026-12-15 09:16","证据":"/ping OK|道|236|192.168.2.116|8848；道.exe 56,950,784 B 09:13"}
json.dump(d,io.open(p,"w",encoding="utf-8"),ensure_ascii=False,indent=2)
p2=r"F:\Daodao\自我状态\版本使用.json"
d2=json.load(io.open(p2,encoding="utf-8-sig"))
d2["版本"]["236"]={
 "立项":"2026-12-15","目标":3,"项":[
  {"项":"两端 2.36 安装包与版本号","验证":"2026-12-15","证据":"build_exe BUILD_OK size=56950784；apk 64,872,297 B vc236 vn2.36"},
  {"项":"语音长句放慢落地","验证":"2026-12-15","证据":"同句 27 字 rate=0 7.22s / rate=-1 8.08s（+11.9%）"},
  {"项":"走路摆幅与两页上线","验证":"2026-12-15","证据":"ampTarget 4.6->5.0；清单 7719333328834694346 / 落地 7719333340574190867 均 finished，线上 data-ver=236"}
 ]}
json.dump(d2,io.open(p2,"w",encoding="utf-8"),ensure_ascii=False,indent=2)
print("OK 236", len(d2["版本"]["236"]["项"]))