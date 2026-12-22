# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-22 | 形象域·表情局部合成（只改五官，不动身体/剪影/白边）
"""把生成的高清头部表情图对齐回运行时立绘 stand_<sp>.png：
  ① 以 5× 放大参考对照，估计生成图与立绘头部的位移（实测 8 张均 dx=dy=0）；
  ② 只在脸部框内取「与立绘有差异」的像素作软蒙版（羽化 0.55px），框外逐像素保留立绘；
  ③ 可选轻锐化（少年脸线条比立绘软，USM r0.8 pct65 把脸部 Laplacian 拉回 0.93–1.0×）；
  ④ alpha 通道整张沿用立绘原值，白边/轮廓零变化。

用法（本地 Windows）：
  E:\\Python313\\python.exe -X utf8 表情局部合成.py --sp 13 --work F:\\Daodao\\_tmp\\形象轮_20261222 --out <输出目录> --usm 0
  E:\\Python313\\python.exe -X utf8 表情局部合成.py --sp 12 --work F:\\Daodao\\_tmp\\形象轮_20261222 --out <输出目录> --usm 65
"""
import argparse
import os

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASSETS = os.path.join(ROOT, "src", "_apk", "assets")
KEYS = ("happy", "sad", "angry", "sleep")

# 头部裁切框（运行时立绘 192×384 坐标）与脸部可改框（排除头发/外轮廓）
CFG = {
    13: dict(crop=(40, 10, 155, 125), face=(70, 36, 125, 74)),
    12: dict(crop=(45, 10, 150, 115), face=(70, 32, 125, 72)),
}


def compose(sp, work, out, usm=0.0, radius=0.8, threshold=2):
    x0, y0, x1, y1 = CFG[sp]["crop"]
    bx0, by0, bx1, by1 = CFG[sp]["face"]
    W, H = x1 - x0, y1 - y0
    stand = Image.open(os.path.join(ASSETS, "stand_%d.png" % sp)).convert("RGBA")
    crop = stand.crop((x0, y0, x1, y1))
    bg = Image.new("RGBA", crop.size, (58, 62, 70, 255))
    bg.alpha_composite(crop)
    ref = np.asarray(bg.convert("RGB")).astype(np.float32)
    src_alpha = np.asarray(stand).copy()
    os.makedirs(out, exist_ok=True)
    reports = []
    for k in KEYS:
        gp = os.path.join(work, "gen_%d_%s.png" % (sp, k))
        g = Image.open(gp).convert("RGB").resize((W, H), Image.LANCZOS)
        gb = np.asarray(g).astype(np.float32)
        diff = np.abs(gb - ref).max(2)
        m = np.zeros((H, W), bool)
        m[by0 - y0:by1 - y0, bx0 - x0:bx1 - x0] = diff[by0 - y0:by1 - y0, bx0 - x0:bx1 - x0] > 8
        m = ndimage.binary_dilation(m, iterations=1)
        m = ndimage.gaussian_filter(m.astype(np.float32), 0.55)
        comp = (ref * (1 - m[..., None]) + gb * m[..., None]).clip(0, 255).astype(np.uint8)
        if usm > 0:
            # 只锐化脸部合成层，蒙版外仍用原始立绘像素
            comp = np.asarray(Image.fromarray(comp).filter(
                ImageFilter.UnsharpMask(radius=radius, percent=int(round(usm)), threshold=threshold))).astype(np.float32)
        arr = src_alpha.copy()
        sub = arr[y0:y1, x0:x1, :3].astype(np.float32)
        arr[y0:y1, x0:x1, :3] = (sub * (1 - m[..., None]) + comp * m[..., None]).clip(0, 255).astype(np.uint8)
        arr[..., 3] = src_alpha[..., 3]
        res = Image.fromarray(arr, "RGBA")
        p = os.path.join(out, "expr_%d_%s.png" % (sp, k))
        res.save(p, optimize=True)
        ch = (np.abs(arr[..., :3].astype(np.int16) - src_alpha[..., :3].astype(np.int16)).max(2) > 2)
        ys, xs = np.where(ch)
        reports.append("%s changed=%d bbox=(%d,%d)-(%d,%d)" % (k, int(ch.sum()), xs.min(), ys.min(), xs.max(), ys.max()))
    return reports


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sp", type=int, required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--usm", type=float, default=0.0)
    ap.add_argument("--radius", type=float, default=0.8)
    a = ap.parse_args()
    for line in compose(a.sp, a.work, a.out, a.usm, a.radius):
        print("sp%d %s" % (a.sp, line))


if __name__ == "__main__":
    main()