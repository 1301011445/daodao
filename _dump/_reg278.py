# -*- coding: utf-8 -*-
import importlib.util, json
spec=importlib.util.spec_from_file_location("q", r"F:\Daodao\tools\问题库.py")
q=importlib.util.module_from_spec(spec); spec.loader.exec_module(q)
r=q.register(
  title="10/11/13 号八帧走路底带不是两只脚（道具岛/宽裙摆包脚），骨链烘焙分腿后仍判 FAIL",
  **{"来源":"骨架优化 2026-12-15",
     "严重度":"P2",
     "说明":"真跑：sp10 起伏0.0%峰0谷0分开0帧；sp11 峰2谷1、分腿后每帧3~4簇(道具岛x=42..47)、脚横跳8.7%；sp13 峰2谷0、裙摆宽184px把两脚连成一片、分开0帧。10/11/13 的 walk8 与 stand 不是同一次出图（10 号旧八帧是另一个发型），重烘焙会换脸，已回滚。卡点：需为这三只重画八帧走路底稿（两脚分开、无道具岛）。第一步：先出 sp13「裙摆开口」一帧，验证底带簇数=2。",
     "key":"art:walk8_split_clean"})
print(json.dumps(r, ensure_ascii=False)[:260])
