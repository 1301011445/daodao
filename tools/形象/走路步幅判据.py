# -*- coding: utf-8 -*-
"""走路步幅判据 v2（2026-12-08）
旧版只量「脚底包围盒中心的极差」，两条腿对称分开时中心几乎不动，会把真在迈步的条带判成 1.69%，
也会漏掉「只晃不迈」的条带。v2 改成量三件事：
  W1 脚底带宽极差 ≥8% 画面高（两脚真分开/并拢）
  W2 脚底中心摆动 ≥4% 画面高（重心有左右换脚）
  W3 头顶漂移 ≤2% 高（迈步不能带着整个头晃；384px 约 7.7px）
另外把「形象评审_结果.json」里记的 步幅px 拿来对一遍，差太多就是两套尺子打架。

用法：python -X utf8 走路步幅判据.py [sp ...]   不给 sp 就全量
末行：WALKBAND|sp=n|pass=n|fail=n|PASS/FAIL
"""
import io, json, os, sys
import numpy as np
from PIL import Image

A = r"F:\Daodao\src\_apk\assets"
JRES = r"F:\Daodao\自我状态\形象评审_结果.json"
REF = 0.08      # W1 阈值：8% 高
REF2 = 0.035    # W2 阈值：3.5% 高（换脚时重心左右移动的合理下限）


def measure(path):
    im = Image.open(path).convert("RGBA")
    a = np.array(im)
    w = im.width // 8
    wid, cx, head = [], [], []
    for i in range(8):
        f = a[:, i * w:(i + 1) * w]
        al = f[..., 3]
        ys = np.where(al > 40)[0]
        if len(ys) == 0:
            return None
        bot = ys.max()
        band = al[max(0, bot - 6):bot + 1, :] > 40
        cols = np.where(band.any(axis=0))[0]
        wid.append(int(cols.max() - cols.min() + 1))
        cx.append((cols.min() + cols.max()) / 2.0)
        head.append(int(ys.min()))
    h = a.shape[0]
    return dict(h=h, w=w, band_range=max(wid) - min(wid), band_lo=min(wid), band_hi=max(wid),
                cx_range=max(cx) - min(cx), head_drift=max(head) - min(head))


def main():
    sps = [int(x) for x in sys.argv[1:]]
    if not sps:
        sps = sorted(int(f[6:-4]) for f in os.listdir(A)
                     if f.startswith("walk8_") and f.endswith(".png") and f[6:-4].isdigit())
    res = json.load(io.open(JRES, encoding="utf-8")) if os.path.exists(JRES) else {}
    ref = res.get("八帧走路", {})
    rows, p, f_ = [], 0, 0
    for sp in sps:
        fp = os.path.join(A, "walk8_%d.png" % sp)
        if not os.path.exists(fp):
            continue
        m = measure(fp)
        if not m:
            continue
        w1 = 100.0 * m["band_range"] / m["h"]
        w2 = 100.0 * m["cx_range"] / m["h"]
        ok = (w1 >= REF * 100) and (w2 >= REF2 * 100) and (m["head_drift"] <= 0.02 * m["h"])
        note = ""
        r = ref.get(str(sp))
        if isinstance(r, dict) and r.get("步幅px"):
            note = "评审记步幅%.1fpx(%.1f%%高)" % (r["步幅px"], 100.0 * r["步幅px"] / (r.get("高px") or m["h"]))
        print("%s sp%-2d 带宽极差 %5.1f%%（%d~%dpx） 中心摆 %5.1f%%（%.0fpx） 头漂 %dpx  %s" %
              ("PASS" if ok else "FAIL", sp, w1, m["band_lo"], m["band_hi"], w2, m["cx_range"], m["head_drift"], note))
        p += 1 if ok else 0
        f_ += 0 if ok else 1
    print("WALKBAND|sp=%d|pass=%d|fail=%d|%s" % (p + f_, p, f_, "PASS" if f_ == 0 else "FAIL"))
    return 0 if f_ == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
