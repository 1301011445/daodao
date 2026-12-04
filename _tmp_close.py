# -*- coding: utf-8 -*-
import importlib.util
spec = importlib.util.spec_from_file_location("wtk", r"F:\Daodao\tools\问题库.py")
wtk = importlib.util.module_from_spec(spec); spec.loader.exec_module(wtk)

try:
    print("CLOSE220", wtk.close("Q-220",
        "已完成：打工人歌/少年歌/积极歌_v26 都在 C1、C2 前插入 4 小节 PC（BASE 68、IV-V 绕圈、两行 8 字词），"
        "删掉桥后 I3 器乐 build，尾奏收 8 小节（积极版前奏 8→12 补时长）；预副歌轮廓 [2,4,6,7,6,4,2,0] 过 L1。"
        "实测 STRUCT|pre=PASS|high=PASS|outro=PASS|len=PASS，三首 171.63/184.82/173.99s，L1-L4 全过。",
        复现=r"E:\Python313\python.exe -X utf8 F:\Daodao\tools\音乐\创作判据\结构判据.py"))
except Exception as e:
    print("C220_FAIL", repr(e))

try:
    print("CLOSE026", wtk.close("Q-026",
        "同上：预副歌落地在两遍副歌前（各 4 小节），段末短收改由 next_lyric（后一段是否副歌）判定，verify 全过。",
        复现=r"结构判据 pre=PASS + 三首生成器自校验全过"))
except Exception as e:
    print("C026_FAIL", repr(e))
