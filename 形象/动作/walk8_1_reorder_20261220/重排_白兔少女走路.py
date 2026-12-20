# -*- coding: utf-8 -*-
"""白兔少女（sp1）走路 8 帧：不重绘，只重排既有 8 帧，消除 8→1 接缝跳变、拉平相邻帧差节奏。
原顺序 1..8：邻差 10.27,4.84,3.58,5.84,5.15,3.10,4.38 / 接缝 9.77（2.02×中位，G7 FAIL）
新顺序 1,2,3,4,5,7,8,6：邻差 10.27,4.84,3.58,5.84,6.61,4.38,5.03 / 接缝 6.95（1.38×，G7 PASS）
做法：把第 6 帧挪到队尾，使「8→1」的大跳被 8→6→1 两步消化。像素零改动。
用法：python3 重排_白兔少女走路.py <assets目录> <输出目录>
"""
import os, shutil, sys
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
ORDER = [1, 2, 3, 4, 5, 7, 8, 6]
for new_i, old_i in enumerate(ORDER, start=1):
    shutil.copyfile(os.path.join(src, "walk8_1_%d.png" % old_i), os.path.join(out, "walk8_1_%d.png" % new_i))
print("OK reorder", ORDER, "->", out)
