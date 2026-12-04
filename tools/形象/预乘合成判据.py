# -*- coding: utf-8 -*-
# 程序版本：v0.2 | 2026-12-04 | 预乘合成判据（含 A/B 等价性，暗环假说已证伪后的定版口径）
r"""第1类四轮（微软 dotnet/winforms）：GDI+ 缩放与预乘 alpha。

【假说与证伪（2026-12-04 实测）】
  假说：GetDisplay 用 Format32bppArgb 目标位图 + HighQualityBicubic 缩放，
        会把透明区 RGB(=0) 插进轮廓，缩放后 Hard() 二值化成 1px 深色描边。
  做法：给 GetDisplay 加 DAO_NOPREMUL 开关，同一构建、同一天同一形象（PickDailySpecies 按日期定）
        A/B 出两张图。
  结果：`_pm_before.png` 与 `_pm_after.png` 逐像素差 = 0（380×235，0 个不同像素）。
  结论：假说被证伪。GDI+ 在 DrawImage 到 Format32bppPArgb 目标时会自行预乘，
        两条路径输出完全一致；轮廓那圈暗边来自**素材本身的深色线稿/体积阴影**，
        不是缩放假象。所以暗环只能当记录量，不能当缺陷判据（否则天天误报）。

判据（改后定版，仍可判）：
  S1 代码：GetDisplay 有预乘分支，且保留 DAO_NOPREMUL 回退（可复验）
  S2 等价：预乘路径与旧路径逐像素差为 0（防回归；任一侧改动导致构图变化即 FAIL）
  S3 硬边：自检图 alpha 只取 0/255 两个值（逐像素透明模式下不该出现半透明毛边）
  S4 护栏：轮廓最外 1px 中位暗差不高于 25 灰度（只挡「整圈被压黑」的退化，不挡线稿）
"""
import os
import re
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd

CS = r"F:\Daodao\src\桌面分身\pet.cs"
A = r"F:\Daodao\_pm_after.png"
B = r"F:\Daodao\_pm_before.png"


def get_func(src, name):
    i = src.find(" " + name + "(")
    if i < 0:
        i = src.find(name + "(")
    if i < 0:
        return ""
    j = src.find("{", i)
    depth = 0
    for k in range(j, len(src)):
        if src[k] == "{":
            depth += 1
        elif src[k] == "}":
            depth -= 1
            if depth == 0:
                return src[i:k + 1]
    return src[i:]


def measure(path):
    a = np.asarray(Image.open(path).convert("RGBA")).astype(np.float32)
    al = a[:, :, 3]
    lum = a[:, :, :3].mean(axis=2)
    solid = al >= 200
    ST = np.ones((3, 3), bool)
    ring = solid & ~nd.binary_erosion(solid, ST, iterations=1)
    inner = nd.binary_erosion(solid, ST, iterations=2)
    if ring.sum() < 50 or inner.sum() < 50:
        return None
    m = inner.astype(np.float32)
    num = nd.uniform_filter(lum * m, 5)
    den = nd.uniform_filter(m, 5)
    ref = np.where(den > 0.05, num / np.maximum(den, 1e-6), np.nan)
    ok = ring & ~np.isnan(ref)
    return int(ring.sum()), float(np.nanmedian((ref - lum)[ok])), int(np.unique(al).size)


def main():
    src = open(CS, encoding="utf-8", errors="ignore").read()
    f = get_func(src, "GetDisplay")
    s1 = ("Format32bppPArgb" in f) and ("DAO_NOPREMUL" in src)
    rows = [("S1", "预乘分支 + 回退开关在", "代码", s1)]

    if os.path.exists(A) and os.path.exists(B):
        a = np.asarray(Image.open(A).convert("RGBA")).astype(np.int16)
        b = np.asarray(Image.open(B).convert("RGBA")).astype(np.int16)
        diff = int((np.abs(a - b).max(axis=2) > 0).sum()) if a.shape == b.shape else -1
        rows.append(("S2", "预乘/旧路径逐像素一致", "差 %d px" % diff, diff == 0))
    else:
        rows.append(("S2", "预乘/旧路径逐像素一致", "缺 A/B 图", False))

    r = measure(A) if os.path.exists(A) else None
    if r is None:
        rows.append(("S3", "alpha 只取 0/255", "无图", False))
        rows.append(("S4", "轮廓中位暗差 ≤25", "无图", False))
        ring = med = nv = 0
    else:
        ring, med, nv = r
        rows.append(("S3", "alpha 只取 0/255", "取值 %d 种" % nv, nv <= 2))
        rows.append(("S4", "轮廓中位暗差 ≤25", "%.1f" % med, med <= 25.0))

    bad = 0
    for tag, name, val, ok in rows:
        print("%s %s %s — %s" % ("PASS" if ok else "FAIL", tag, name, val))
        bad += 0 if ok else 1
    print("PREMUL|ring=%d|med=%.1f|fail=%d|%s" % (ring, med, bad, "PASS" if bad == 0 else "FAIL"))
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
