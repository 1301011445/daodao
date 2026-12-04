# -*- coding: utf-8 -*-
import json, io

LED = r"F:\Daodao\自我状态\版本账本.json"
USE = r"F:\Daodao\自我状态\版本使用.json"
T = "2026-12-04 15:42"
POINT = ("启动再瘦身 + 动作/表情：表情整图 35 张（含笑帧）从 LoadPoses 关键路径挪到后台线程 LoadExprArt()，"
         "自检出图 dumpWait 等它就绪，口径不变；走路起步/收步加 0.22s 阻尼 + 亚像素累加（计划速度推进相位，慢走不再整像素顿）；"
         "换表情 0.2s 落定回弹 + 表情持续期每 2.4~4.4s 一次 1.2px 头部微动（fy<0.24 加权归零）")
VAL = ("loadMs 271→199（1.90 的 514→199，-61%）、avgMs 0.93~1.04；走路 7/7、蒙皮 PASS、预乘 PASS、"
       "形象评审 A8 12/12 + A3 全清、打包 6/6、自检 0 问题")

with io.open(LED, encoding="utf-8") as f:
    j = json.load(f)
j["current"] = 192
j["versions"].append({
    "版本": "1.92",
    "versionName": "1.92",
    "versionCode": 192,
    "时间": T,
    "要点": POINT,
    "验证": "2026-12-04",
    "三项真验": {
        "exe 编译": "BUILD_OK size=48787968 proc=1 res=262",
        "apk 打包": "APKPACK 6/6 PASS vc192 vn1.92",
        "页面发布": "finished 7715348237665946823 / 7715348270381436143",
    },
})
j["检测"] = {
    "时间": T, "电脑": "192", "apk": "192", "页面": "192", "线上": "192",
    "手机": "176", "手机上报时间": "2026-12-02 19:56:23", "一致": False, "落后": {"手机": 0},
}
j["真用"]["电脑"] = {"版本": 192, "最后": T}
with io.open(LED, "w", encoding="utf-8") as f:
    json.dump(j, f, ensure_ascii=False, indent=2)

with io.open(USE, encoding="utf-8") as f:
    u = json.load(f)
u["版本"]["192"] = {"版本": 192, "时间": T,
                   "说明": "表情图后台加载 + 走路起停阻尼/亚像素 + 表情落定与头部微动"}
with io.open(USE, "w", encoding="utf-8") as f:
    json.dump(u, f, ensure_ascii=False, indent=2)
print("OK current=192 versions=%d use=%s" % (len(j["versions"]), "192" in u["版本"]))
