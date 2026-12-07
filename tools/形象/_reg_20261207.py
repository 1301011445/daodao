# -*- coding: utf-8 -*-
"""本轮形象改动的登记：关 Q-235，开 face_10 触边（A6 素材侧）"""
import importlib.util, sys

spec = importlib.util.spec_from_file_location("wk", r"F:\Daodao\tools\问题库.py")
wk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wk)

note = ("2026-12-07：① dump 前 4 帧画的是上一个形象 → PaintAll 0.3s 溶解没走完就截图，"
        "改成 --dump 时不溶解（dumpNoBlend）；② 每帧各自拉 186 → 改按整套基准高统一缩放（WalkFrameArt/walkRefH）；"
        "③ sp6/sp7 只有走路表没有八帧 → 切出 walk8_6_1..8 / walk8_7_1..8 并重建。"
        "实测：sp8 底留白 4|14 → 11..18，sp6 0|4 → 14..19，sp11 → 10..17，最小 10px 不贴底，"
        "同角色八帧亮度 68.7±0.2（不再换人）。A6 判据把'动画 bob'与'没对齐'分开：min≥4 且极差≤8。")
复现 = ("E:\\Python313\\python.exe F:\\Daodao\\道.exe --dump 后跑 "
        "python -X utf8 F:\\Daodao\\tools\\形象\\_chk_frame.py F:\\Daodao\\selfcheck_walk8_*.png；"
        "底留白 min≥4 且极差≤8 即算通过")
wk.close('Q-235', note, 复现)

qid = wk.register(
    "face_10.png 顶到画布四边（A6 素材侧唯一红项）",
    来源="形象评审 A1–A10",
    严重度="P3",
    说明=("face_10 是 157x512 的整高脸条，内容压在四边，A6 判'素材触边'。"
          "今天试过四周补 2px 透明边：触边清了，但 A9 表情对齐从 20/20 掉到 16/20（脸位比例被改），"
          "已回滚。结论是不能补边，得重画/重出这张脸，让五官留在画面内且四周 ≥2px 空白。"),
    key="face10_edge")
print("REGISTERED", qid)
print(wk.summary())
