"""把 --dumpexpr 的表情帧和 _bundle 里的素材逐个比对，找出每一帧实际用的是哪张图。"""
import glob
import os

import numpy as np
from PIL import Image

D = r"F:\Daodao"
B = r"F:\Daodao\src\桌面分身\_bundle"

cands = sorted(glob.glob(os.path.join(B, "*.png")))
print("候选素材", len(cands), "张")


def sig_of(arr):
    ys, xs = np.where(arr[:, :, 3] > 10)
    a2 = arr[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return np.array(Image.fromarray(a2).convert("RGBA").resize((160, 240))), a2.shape


base = {}
for c in cands:
    try:
        a = np.array(Image.open(c).convert("RGBA"))
        base[c] = sig_of(a)[0]
    except Exception:
        pass

for m in ["happy", "angry", "sad", "plain", "sleep", "laugh0", "laugh5"]:
    p = os.path.join(D, "exprcheck_%s.png" % m)
    a = np.array(Image.open(p).convert("RGBA"))
    s, shape = sig_of(a)
    best = sorted((np.abs(s - base[c]).mean(), os.path.basename(c)) for c in base)[:2]
    print("%-7s 画面 %dx%d | 最像 %s(%.1f) 次 %s(%.1f)" % (m, shape[1], shape[0], best[0][1], best[0][0], best[1][1], best[1][0]))
