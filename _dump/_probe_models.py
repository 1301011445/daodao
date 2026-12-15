# -*- coding: utf-8 -*-
import io,json,urllib.request,time
k=io.open(r"F:\Daodao\src\桌面分身\key.txt",encoding="utf-8").read().strip().splitlines()[0]
API="https://open.bigmodel.cn/api/paas/v4/chat/completions"
for m in ("glm-4.5-flash","glm-4-flash-250414","glm-z1-flash","glm-4-plus","glm-4-long"):
    body=json.dumps({"model":m,"messages":[{"role":"user","content":"回一个字：好"}],"max_tokens":8}).encode()
    req=urllib.request.Request(API,data=body,method="POST",headers={"Content-Type":"application/json","Authorization":"Bearer "+k})
    t0=time.time()
    try:
        r=json.loads(urllib.request.urlopen(req,timeout=25).read().decode())
        print(m,"OK",int((time.time()-t0)*1000),"ms",r["choices"][0]["message"]["content"][:20])
    except Exception as e:
        print(m,"ERR",int((time.time()-t0)*1000),"ms",str(e)[:60])
