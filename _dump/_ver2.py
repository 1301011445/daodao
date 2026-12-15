import json, io
p = r"F:\Daodao\自我状态\版本使用.json"
d = json.load(io.open(p, encoding="utf-8-sig"))
ver = d.setdefault("版本", {})
if "235" in ver:
    print("ALREADY")
else:
    ver["235"] = {
        "立项": "2026-12-15", "目标": 3,
        "项": [
            {"项": "两端 v235 安装包与版本号", "验证": "2026-12-15",
             "证据": "build_exe BUILD_OK size=56950784；/ping 235；apk 64,872,297 B vc235 apksigner exit=0；自检 apk HTML_VER=235"},
            {"项": "合成判据 C1-C9 全绿（采样档与整像素源矩形）", "验证": "2026-12-15",
             "证据": "COMPOSE|n=9|pass=8|fail=0|warn=1|PASS"},
            {"项": "两页线上 data-ver=235 与新短链", "验证": "2026-12-15",
             "证据": "release 7719330442729999598/7719330349659000013 finished；线上 data-ver=235 data-exe=IXoiVJkFkf data-apk=evt9262w4D"}
        ]
    }
    io.open(p, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=2))
    print("ADDED 235")
