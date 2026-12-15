import json, io
p=r"F:\Daodao\自我状态\版本账本.json"
d=json.load(io.open(p,encoding="utf-8"))
vs=d.setdefault("versions",[])
if not any(str(v.get("ver"))=="237" for v in vs):
    vs.append({"ver":237,"versionName":"2.37","date":"2026-12-15 10:25",
      "内容":"内嵌立绘按 4 倍绘制高上限重压：36 张超限图降采样 + 全部 PNG optimize，exe 57,950,784→46,606,336 B，私有内存 154→60 MB",
      "三项真验":{
        "exe 编译":"build_exe BUILD_OK size=46606336 proc=1 res=296；/ping 回 OK|道|237",
        "渲染未变":"selfcheck_p8_stand 380x235 软边 0.0% 中心偏 1.5px 高 183（与 236 一致）；walk8_1 软边 9.8%",
        "形象评审":"评审表A1_A10 IMG10|checks=10|pass=10|fail=0|PASS",
        "两页上线":"清单 7719350147948449013 / 落地 7719350150862654650 finished；线上 data-ver=237",
        "手机端":"build.ps1 done；apk 64,872,297 B vc237；apksigner exit=0"}})
    d["current"]=237
    d.setdefault("真用",{})["电脑"]={"版本":"237","最后":"2026-12-15 10:25","证据":"/ping OK|道|237；WS 104MB Priv 60MB"}
    d.setdefault("notes",{})["237"]="内嵌资源降采样：exe -11.3MB，私有内存 -61%，渲染与 A1-A10 不变"
json.dump(d,io.open(p,"w",encoding="utf-8"),ensure_ascii=False,indent=2)
p2=r"F:\Daodao\自我状态\版本使用.json"
d2=json.load(io.open(p2,encoding="utf-8-sig"))
d2["版本"]["237"]={"立项":"2026-12-15","目标":3,"项":[
  {"项":"exe 体积与资源完整性","验证":"2026-12-15","证据":"46,606,336 B（-19.5%），res=296 未少"},
  {"项":"内存下降","验证":"2026-12-15","证据":"/gc MEM ws=104 priv=60（改前 196/154）"},
  {"项":"渲染与形象评审不回归","验证":"2026-12-15","证据":"dump 软边 0.0%、A1-A10 10/10 PASS"}]}
json.dump(d2,io.open(p2,"w",encoding="utf-8"),ensure_ascii=False,indent=2)
print("237 OK")