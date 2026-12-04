# -*- coding: utf-8 -*-
import json, io

LED = r"F:\Daodao\自我状态\版本账本.json"
USE = r"F:\Daodao\自我状态\版本使用.json"
T = "2026-12-04 14:56"
POINT = ("启动瘦身：立绘从「启动就解 14 只」改成只解当天那只（FaceAt/FaceCur 懒加载）；"
         "场景图 6 张 1920×1080 改 SceneAt 懒加载；删掉全工程无人读取的 28 张侧身/背面白解。"
         "实测 loadMs 512.2→271.0（-47%）、firstMs 80.9、avgMs 0.88、fps 1135；常驻 WS 124.2→75.8MB、私有 50.8MB")
VAL = ("走路判据 7/7、蒙皮 PASS fail=0、预乘 PASS fail=0、形象评审 A8 12/12 + A3 全清、"
       "打包判据 6/6、自检.py 全 OK（登记问题 0）")

with io.open(LED, encoding="utf-8") as f:
    j = json.load(f)
j["current"] = 191
j["versions"].append({
    "版本": "1.91",
    "versionName": "1.91",
    "versionCode": 191,
    "时间": T,
    "要点": POINT,
    "验证": "2026-12-04",
    "三项真验": {
        "exe 编译": "BUILD_OK size=48786944 proc=1 res=262",
        "apk 打包": "APKPACK 6/6 PASS vc191 vn1.91",
        "页面发布": "finished 7715338124981898507 / 7715338158238174498",
    },
})
j["检测"] = {
    "时间": T,
    "电脑": "191",
    "apk": "191",
    "页面": "191",
    "线上": "191",
    "手机": "176",
    "手机上报时间": "2026-12-02 19:56:23",
    "一致": False,
    "落后": {"手机": 0},
}
j["真用"]["电脑"] = {"版本": 191, "最后": T}
with io.open(LED, "w", encoding="utf-8") as f:
    json.dump(j, f, ensure_ascii=False, indent=2)

with io.open(USE, encoding="utf-8") as f:
    u = json.load(f)
u["版本"]["191"] = {"版本": 191, "时间": T,
                   "说明": "启动瘦身：立绘/场景图懒加载，删 28 张白解；loadMs 512→271ms，内存 124→75.8MB"}
with io.open(USE, "w", encoding="utf-8") as f:
    json.dump(u, f, ensure_ascii=False, indent=2)
print("OK current=%s versions=%d use=%s" % (j["current"], len(j["versions"]), "191" in u["版本"]))
