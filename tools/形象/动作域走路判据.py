# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-20 | 动作域·走路循环 8 帧判据（G1–G8）
"""动作域体检：14 个物种的走路循环 walk8_<sp>_<1..8>.png 是否真的“走起来”。

为什么要有：2026-12-18 八域报告的「动作」只有一句「帧数 8、尺寸统一、异常 0」，
重复帧、原地不动、接缝跳变都查不出来。本判据补上真看动作的 8 道门。

门：
  G1 齐全      8 帧文件都在
  G2 统一尺寸  8 帧同尺寸、RGBA、非空（alpha>40 像素 ≥1%）
  G3 不裁边    四边 alpha 最大值 ≤16
  G4 脚底基线  最低不透明行极差 ≤2px（走起来人不上下弹）
  G5 无重复帧  任意两帧平均绝对差 ≥0.5（第 1 帧=第 5 帧会在此露馅）
  G6 无静止帧  相邻帧差最小值 ≥2.0
  G7 节奏稳定  相邻帧差 最大/最小 ≤3.0，且 接缝(8→1) ≤1.6×相邻中位
  G8 迈步证据  下肢带(内容框下 20%) 轮廓水平跨度极差 ≥3%W 或 重心 x 极差 ≥2%W

用法：
  python3 动作域走路判据.py                      # 体检默认 assets 目录 0..13 全物种
  python3 动作域走路判据.py --dir <目录> --sp 12  # 体检某目录下 walk8_12_1..8.png
  可选 --json out.json
末行：ACT|species=…|pass=…|fail=…|PASS/FAIL
退出码：0 全过；1 有 FAIL
"""
import io
import json
import os
import re
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_DIR = os.path.join(ROOT, "src", "_apk", "assets")
SP_ALL = list(range(14))


def load(p):
    im = Image.open(p)
    return im.mode, np.asarray(im.convert("RGBA")).astype(np.int32)


def metrics(frames):
    """frames: 8 个 HxWx4 数组。返回指标 dict 与失败门列表。"""
    fails = []
    H, W = frames[0].shape[:2]
    # G2
    sizes_ok = len({f.shape for f in frames}) == 1
    mode_ok = frames[0].shape[2] == 4
    areas = [int((f[..., 3] > 40).sum()) for f in frames]
    nonempty = min(areas) >= 0.01 * H * W
    if not (sizes_ok and mode_ok and nonempty):
        fails.append("G2")
    # G3
    edges = [int(f[0, :, 3].max() + f[-1, :, 3].max() + f[:, 0, 3].max() + f[:, -1, 3].max()) for f in frames]
    if max(edges) > 16:
        fails.append("G3")
    # G4 + 下肢带
    bots, cxs, spreads = [], [], []
    for f in frames:
        al = f[..., 3] > 40
        ys, xs = np.where(al)
        y0, y1 = int(ys.min()), int(ys.max())
        bots.append(y1)
        bh = y1 - y0
        low = al[int(y0 + bh * 0.80):y1 + 1, :]
        ly, lx = np.where(low)
        cxs.append(float(lx.mean()) / W * 100.0)
        spreads.append((int(lx.max()) - int(lx.min())) / W * 100.0)
    bot_range = max(bots) - min(bots)
    if bot_range > 2:
        fails.append("G4")
    # G5 / G6 / G7
    adj = [float(np.abs(frames[i] - frames[(i + 1) % 8]).mean()) for i in range(8)]
    pair = min(float(np.abs(frames[i] - frames[j]).mean()) for i in range(8) for j in range(i + 1, 8))
    adj_min, adj_max = min(adj), max(adj)
    mid = float(np.median(adj[:7])) if len(adj) >= 8 else 1.0
    seam = adj[7] if len(adj) >= 8 else 0.0
    seam_x = seam / mid if mid > 1e-6 else 99.0
    ratio = adj_max / adj_min if adj_min > 1e-6 else 99.0
    if pair < 0.5:
        fails.append("G5")
    if adj_min < 2.0:
        fails.append("G6")
    if ratio > 3.0 or seam_x > 1.6:
        fails.append("G7")
    # G8
    cx_p2p = max(cxs) - min(cxs)
    spread_osc = max(spreads) - min(spreads)
    if not (spread_osc >= 3.0 or cx_p2p >= 2.0):
        fails.append("G8")
    m = dict(size="%dx%d" % (W, H), areas=(min(areas), max(areas)), edge_max=max(edges),
             bottom_range=bot_range, adj_min=round(adj_min, 2), adj_max=round(adj_max, 2),
             ratio=round(ratio, 2), seam_x=round(seam_x, 2), pair_min=round(pair, 2),
             cx_p2p=round(cx_p2p, 2), spread_osc=round(spread_osc, 2))
    return m, fails


def check_species(d, sp):
    paths = [os.path.join(d, "walk8_%d_%d.png" % (sp, i)) for i in range(1,9)]
    miss = [i + 1 for i, p in enumerate(paths) if not os.path.exists(p)]
    if miss:
        return dict(sp=sp, ok=False, fails=["G1"], missing=miss, m={})
    modes, fr = [], []
    for p in paths:
        mode, a = load(p)
        modes.append(mode)
        fr.append(a)
    if any(md != "RGBA" for md in modes):
        return dict(sp=sp, ok=False, fails=["G2"], missing=[], m={"mode": ",".join(sorted(set(modes)))})
    m, fails = metrics(fr)
    return dict(sp=sp, ok=(not fails), fails=fails, missing=[], m=m)


def main():
    args = sys.argv[1:]
    d = DEFAULT_DIR
    sps = list(SP_ALL)
    jout = None
    i = 0
    while i < len(args):
        if args[i] == "--dir":
            d = args[i + 1]; i += 2
        elif args[i] == "--sp":
            sps = [int(args[i + 1])]; i += 2
        elif args[i] == "--json":
            jout = args[i + 1]; i += 2
        else:
            i += 1
    print("动作域·走路循环 8 帧判据 v1.0  目录 %s" % d)
    print("门：G1齐全 G2尺寸 G3不裁边 G4脚底基线 G5无重复帧 G6无静止帧 G7节奏+接缝 G8迈步证据")
    rows = []
    for sp in sps:
        r = check_species(d, sp)
        rows.append(r)
        if r["missing"]:
            print("sp%-2d  FAIL G1 缺帧 %s" % (sp, r["missing"]))
        elif "size" not in r["m"]:
            print("sp%-2d  FAIL %s %s" % (sp, ",".join(r["fails"]), r["m"]))
        else:
            m = r["m"]
            print("sp%-2d  %s  %s 底差%s 邻差%s~%s 比%s 缝%s× 近帧对%s 心摆%s%% 展摆%s%%  %s" % (
                sp, "PASS" if r["ok"] else "FAIL", m["size"], m["bottom_range"], m["adj_min"], m["adj_max"],
                m["ratio"], m["seam_x"], m["pair_min"], m["cx_p2p"], m["spread_osc"],
                ",".join(r["fails"]) if r["fails"] else ""))
    npass = sum(1 for r in rows if r["ok"])
    nfail = len(rows) - npass
    missing = [r["sp"] for r in rows if r["missing"]]
    print("ACT|species=%d|pass=%d|fail=%d|missing=%s|%s" % (len(rows), npass, nfail, missing, "PASS" if nfail == 0 else "FAIL"))
    if jout:
        with io.open(jout, "w", encoding="utf-8") as f:
            json.dump(dict(dir=d, rows=rows, pass_n=npass, fail_n=nfail), f, ensure_ascii=False, indent=1)
    sys.exit(0 if nfail == 0 else 1)


if __name__ == "__main__":
    main()