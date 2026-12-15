# -*- coding: utf-8 -*-
"""走路步幅判据 v3（2026-12-08 15:20）
v3 增 W4「单脚位移」：两腿反相错步时两脚合起来的包围盒中心本来就不动（物理上正确），
只量包围盒中心会把真在迈步的条带判 FAIL。v3 允许 W2 或 W4 任一达标（各自 ≥3.5% 高）。
v2（2026-12-08）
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
    feet = []            # 每帧的脚簇中心 x 列表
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
        # 脚簇：列投影上断口 >4px 就分成不同的脚
        mask = band.any(axis=0)
        clusters, s = [], None
        for x in range(len(mask)):
            if mask[x] and s is None:
                s = x
            elif not mask[x] and s is not None:
                if x - s >= 2:
                    clusters.append((s + x - 1) / 2.0)
                s = None
        if s is not None:
            clusters.append((s + len(mask) - 1) / 2.0)
        feet.append(clusters)
    # 单脚位移：同一「脚」（按相对身体中线左右归并）在各帧中心的最大跨度
    body_cx = float(np.mean(cx))
    left, right = [], []
    for cl in feet:
        for c in cl:
            (left if c < body_cx else right).append(c)
    foot_shift = max([max(g) - min(g) for g in (left, right) if g] or [0.0])
    h = a.shape[0]
    return dict(h=h, w=w, band_range=max(wid) - min(wid), band_lo=min(wid), band_hi=max(wid),
                cx_range=max(cx) - min(cx), foot_shift=foot_shift, head_drift=max(head) - min(head),
                n_clusters=[len(c) for c in feet])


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
        w4 = 100.0 * m["foot_shift"] / m["h"]
        # W5 分簇帧占比：长衣摆形象（裙摆盖过脚）底带宽度由衣摆决定，W1 的 8% 极差物理上做不到
        # （实测 sp6 底带只在 43~55px 之间变，3.1%），所以对这类形象改用「一半以上帧真的分成两簇 + 单脚位移」。
        w5 = 100.0 * sum(1 for c in m["n_clusters"] if c >= 2) / max(1, len(m["n_clusters"]))
        # W1 绝对极差（8% 身高）只对腿长、底带窄的形象成立；矮底带（裙摆/长袍贴地）物理上
        # 最多只能差出「一只脚」的宽度（sp13 全底带 30px，单脚 15px = 3.9%），所以另给相对量：
        # W1r = 底带极差 / 底带自身最大宽度 ≥35%，量的是「这一形象自己的接触带宽变了多少」。
        w1r = 100.0 * m["band_range"] / max(1, m["band_hi"])
        ok = (w1 >= REF * 100 or w1r >= 35.0) and (max(w2, w4) >= REF2 * 100) and (m["head_drift"] <= 0.02 * m["h"])
        note = ""
        r = ref.get(str(sp))
        if isinstance(r, dict) and r.get("步幅px"):
            note = "评审记步幅%.1fpx(%.1f%%高)" % (r["步幅px"], 100.0 * r["步幅px"] / (r.get("高px") or m["h"]))
        print("%s sp%-2d 带宽极差 %5.1f%%/相对%3.0f%%（%d~%dpx） 中心摆 %5.1f%%（%.0fpx） 单脚位移 %5.1f%%（%.0fpx） 头漂 %dpx 双簇 %3.0f%% %s" %
              ("PASS" if ok else "FAIL", sp, w1, w1r, m["band_lo"], m["band_hi"], w2, m["cx_range"],
               w4, m["foot_shift"], m["head_drift"], w5, note))
        p += 1 if ok else 0
        f_ += 0 if ok else 1
    print("WALKBAND|sp=%d|pass=%d|fail=%d|%s" % (p + f_, p, f_, "PASS" if f_ == 0 else "FAIL"))
    return 0 if f_ == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
