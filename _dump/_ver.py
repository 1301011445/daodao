import json, io, os
p = r"F:\Daodao\自我状态\版本账本.json"
d = json.load(io.open(p, encoding="utf-8-sig"))
vs = d.setdefault("versions", [])
if any(v.get("versionCode") == 235 for v in vs):
    print("ALREADY")
else:
    vs.append({
        "版本": "2.35", "versionName": "2.35", "versionCode": 235,
        "时间": "2026-12-15 09:08",
        "要点": "第2类落地：dao.html 采样档 imageSmoothingQuality='high'；两端条带切片源 y 取整（pet.cs L10462 / dao.html L1192），消除半像素源矩形逐帧重采样；合成判据扩到 C1-C9",
        "验证": "2026-12-15",
        "三项真验": {
            "exe 编译": "build_exe.ps1 BUILD_OK size=56950784 proc=1 res=296；/ping 回 OK|道|235",
            "判据": "tools\\界面\\合成判据.py COMPOSE|n=9|pass=8|fail=0|warn=1|PASS（改前 6/9 C7 C8 FAIL）",
            "两页上线": "清单 release 7719330442729999598 finished；落地 7719330349659000013 finished；线上 data-ver=235、data-exe=IXoiVJkFkf、data-apk=evt9262w4D",
            "手机端": "build.ps1 done；apksigner verify exit=0；包 64,872,297 B vc235；自检 apk 内 HTML_VER=235、桥接 46 个方法"
        }
    })
    io.open(p, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=2))
    print("ADDED 235")
