# -*- coding: utf-8 -*-
import json, io

LED = r"F:\Daodao\自我状态\版本账本.json"
USE = r"F:\Daodao\自我状态\版本使用.json"
T = "2026-12-04 16:20"
POINT = ("启动与落脚：右键菜单构建实测 31~47ms（几十项 + 托盘 + 图标抠图），改为窗口出来 400ms 后用 UI 定时器建，"
         "冷启动 loadMs 199→158；八帧步态加落脚冲击：每半圈（π 相位）落地一次，压 1.7px + 压扁 1.3%，"
         "按真实帧间隔 22:1 衰减（约 0.06s），只作用落脚瞬间不再整体浮")
VAL = ("走路 7/7、蒙皮 PASS fail=0、预乘 PASS fail=0、形象评审 A8 12/12 + A3 全清、打包 6/6、自检 0 问题")

with io.open(LED, encoding="utf-8") as f:
    j = json.load(f)
j["current"] = 193
j["versions"].append({
    "版本": "1.93", "versionName": "1.93", "versionCode": 193, "时间": T,
    "要点": POINT, "验证": "2026-12-04",
    "三项真验": {
        "exe 编译": "BUILD_OK size=48788480 proc=1 res=262",
        "apk 打包": "APKPACK 6/6 PASS vc193 vn1.93",
        "页面发布": "finished 7715350859849321491 / 7715350892698635448",
    },
})
j["检测"] = {"时间": T, "电脑": "193", "apk": "193", "页面": "193", "线上": "193",
             "手机": "176", "手机上报时间": "2026-12-02 19:56:23", "一致": False, "落后": {"手机": 0}}
j["真用"]["电脑"] = {"版本": 193, "最后": T}
with io.open(LED, "w", encoding="utf-8") as f:
    json.dump(j, f, ensure_ascii=False, indent=2)

with io.open(USE, encoding="utf-8") as f:
    u = json.load(f)
u["版本"]["193"] = {"版本": 193, "时间": T, "说明": "菜单延后 400ms 建 + 落脚冲击（loadMs 199→158）"}
with io.open(USE, "w", encoding="utf-8") as f:
    json.dump(u, f, ensure_ascii=False, indent=2)
print("OK 193 versions=%d" % len(j["versions"]))
