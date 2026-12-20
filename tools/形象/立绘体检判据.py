# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-20 | 形象域·立绘体检判据（H1–H6）
"""形象域体检：14 个物种的运行中立绘 stand_<sp>.png 是否合规格、够高、够清楚、站得稳。

为什么要有：2026-12-18 八域报告的「形象」只量了 形象\\v69 包（文件数/尺寸统一），
没量运行时真正加载的 assets\\stand_<sp>.png。实测 14 张立绘里 5 张不达标：
sp7 黑发少年清晰度垫底（归一体高后 Laplacian std 18.2）、sp8 银发剑客/sp9 魔法师少女/sp13 青衫少女/sp12 白衫少年（少年）
体高不到 352（299–338，别人 361–382），其中 sp12 还同时清晰度不够、肩线有锯齿缺口。

门：
  H1 规格      192×384、RGBA、alpha>=200 主体像素 >=8000
  H2 不裁边    四边 alpha 最大值 <=16
  H3 体高      alpha>=200 主体框高度 ∈ [352, 385]
  H4 水平居中  bbox 中心 x 与画布中心 95.5 差 <=6px
  H5 清晰度    按体高归一到 360 后，主体腐蚀 2px 内的 Laplacian std >= 25
  H6 脚底基线  bbox 底边 y ∈ [372, 383]

用法：
  python3 立绘体检判据.py                                  # 体检 assets 全部 14 物种
  python3 立绘体检判据.py --file <立绘.png> --sp 12        # 体检单张候选
  可选 --dir <目录>、--json out.json
末行：LOOK|species=…|pass=…|fail=…|PASS/FAIL ；单张：LOOK|sp=12|checks=6|pass=…|fail=…|PASS/FAIL
退出码：0 全过；1 有 FAIL
"""
import io
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_DIR = os.path.join(ROOT, "src", "_apk", "assets")
SP_ALL = list(range(14))
W0, H0 = 192, 384


def metrics(path):
    im = Image.open(path)
    ok_mode = (im.mode == "RGBA")
    a = np.asarray(im.convert("RGBA")).astype(np.int32)
    H, W = a.shape[:2]
    al = a[..., 3]
    m = al >= 200
    ys, xs = np.where(m)
    if ys.size == 0:
        return None, ["H1"]
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    bw, bh = x1 - x0 + 1, y1 - y0 + 1
    edge = int(al[0, :].max() + al[-1, :].max() + al[:, 0].max() + al[:, -1].max())
    cx = (x0 + x1) / 2.0
    # 归一到体高 360 测清晰度
    s = 360.0 / bh
    r = im.convert("RGBA").resize((max(1, int(round(W * s))), max(1, int(round(H * s)))), Image.LANCZOS)
    ar = np.asarray(r).astype(np.float32)
    g = ar[..., :3].mean(2)
    mm = ndimage.binary_erosion(ar[..., 3] >= 200, iterations=2)
    lap_std = float(ndimage.laplace(g)[mm].std()) if mm.sum() > 50 else 0.0
    fails = []
    if not (im.size == (W0, H0) and ok_mode and int(m.sum()) >= 8000):
        fails.append("H1")
    if edge > 16:
        fails.append("H2")
    if not (352 <= bh <= 385):
        fails.append("H3")
    if abs(cx - (W0 - 1) / 2.0) > 6:
        fails.append("H4")
    if lap_std < 25.0:
        fails.append("H5")
    if not (372 <= y1 <= 383):
        fails.append("H6")
    return dict(size="%dx%d" % (W, H), mode=im.mode, bbox="%dx%d" % (bw, bh), top=y0, bottom=y1,
                cx=round(cx, 1), edge=edge, area=int(m.sum()), lap=round(lap_std, 2)), fails


def fmt(sp, m, fails, ok):
    return "sp%-2d %s %s %s 顶%d 底%d 心%s 边%d 面积%d lap%.2f  %s" % (
        sp, "PASS" if ok else "FAIL", m["size"], m["bbox"], m["top"], m["bottom"], m["cx"], m["edge"],
        m["area"], m["lap"], ",".join(fails))


def main():
    args = sys.argv[1:]
    d = DEFAULT_DIR
    sps = list(SP_ALL)
    f = None
    fsp = 0
    jout = None
    i = 0
    while i < len(args):
        if args[i] == "--dir":
            d = args[i + 1]; i += 2
        elif args[i] == "--sp":
            fsp = int(args[i + 1])
            if f is None:
                sps = [fsp]
            i += 2
        elif args[i] == "--file":
            f = args[i + 1]; i += 2
        elif args[i] == "--json":
            jout = args[i + 1]; i += 2
        else:
            i += 1
    print("形象域·立绘体检判据 v1.0  门：H1规格 H2不裁边 H3体高352-385 H4居中 H5清晰度≥25 H6脚底372-383")
    rows = []
    if f:
        m, fails = metrics(f)
        ok = (not fails) and m is not None
        print("文件 %s" % f)
        print("LOOK|sp=%d|checks=6|pass=%d|fail=%d|%s" % (fsp, 6 - len(fails), len(fails), "PASS" if ok else "FAIL"))
        if jout:
            json.dump(dict(file=f, sp=fsp, m=m, fails=fails, ok=ok), io.open(jout, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        sys.exit(0 if ok else 1)
    print("目录 %s" % d)
    for sp in sps:
        p = os.path.join(d, "stand_%d.png" % sp)
        if not os.path.exists(p):
            print("sp%-2d FAIL 缺文件 stand_%d.png" % (sp, sp))
            rows.append(dict(sp=sp, ok=False, fails=["H1"], missing=True))
            continue
        m, fails = metrics(p)
        ok = (not fails) and m is not None
        print(fmt(sp, m or dict(size="?", bbox="?", top=-1, bottom=-1, cx=0, edge=0, area=0, lap=0), fails, ok))
        rows.append(dict(sp=sp, ok=ok, fails=fails, m=m))
    npass = sum(1 for r in rows if r["ok"])
    nfail = len(rows) - npass
    print("LOOK|species=%d|pass=%d|fail=%d|fail_sp=%s|%s" % (
        len(rows), npass, nfail, [r["sp"] for r in rows if not r["ok"]], "PASS" if nfail == 0 else "FAIL"))
    if jout:
        json.dump(dict(dir=d, rows=rows), io.open(jout, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sys.exit(0 if nfail == 0 else 1)


if __name__ == "__main__":
    main()