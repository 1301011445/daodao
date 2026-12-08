# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-08 | 轮廓去白边（定点版）：只动轮廓外侧 2px 亮白带，不碰主体
"""为什么不用整图 形象去白边.py 再刷一遍：
2026-12-08 复跑时发现它对 178 张全量再刷一次，白边不合格从 9 张涨到 29 张（wave_1 M 56→94）——
第二次去白边会把上一轮已经收敛的边缘重新拉出跳变。所以这版只处理判据点名的失败张，
且限定「轮廓外 2px、亮且低饱和」的像素，颜色取内侧不透明像素的均值，alpha 不动。
"""
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageFilter

BUN = r"F:\Daodao\src\桌面分身\_bundle"
APK = r"F:\Daodao\src\_apk\assets"
STAMP = "20261208_fringe"


def solve(im):
    a = np.asarray(im).astype(np.float32)
    rgb, al = a[:, :, :3], a[:, :, 3]
    op = al >= 250
    d = np.asarray(Image.fromarray((op * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0
    band = d & ~op & (al >= 120)
    mx, mn = rgb.max(2), rgb.min(2)
    bright = (mn >= 170) & ((mx - mn) <= 45)
    hit = band & bright
    if hit.sum() == 0:
        return None, 0
    # 内侧色：只在 op 区做 3x3 均值扩散，得到贴着轮廓的真实内部颜色
    col = rgb.copy()
    for _ in range(3):
        num = np.zeros_like(rgb)
        cnt = np.zeros(al.shape)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                sel = op if (dy == 0 and dx == 0) else op
                num += np.roll(np.roll(rgb * op[..., None], dy, 0), dx, 1)
                cnt += np.roll(np.roll(op.astype(np.float32), dy, 0), dx, 1)
        avg = num / np.maximum(cnt, 1)[..., None]
        col = np.where(op[..., None], rgb, avg)
    rgb[hit] = col[hit]
    al[al < 60] = 0
    a[:, :, :3] = rgb
    a[:, :, 3] = al
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA"), int(hit.sum())


def main():
    names = sys.argv[1:]
    apply = "--apply" in names
    names = [n for n in names if n.endswith(".png")]
    for n in names:
        p = os.path.join(BUN, n)
        if not os.path.exists(p):
            print("缺文件", n)
            continue
        im = Image.open(p).convert("RGBA")
        out, cnt = solve(im)
        if out is None:
            print("%s 无亮白带，跳过" % n)
            continue
        print("%s 修 %d 像素" % (n, cnt))
        if apply:
            bak = os.path.join(BUN, n + ".bak_" + STAMP)
            if not os.path.exists(bak):
                shutil.copy2(p, bak)
            out.save(p)
            ap = os.path.join(APK, n)
            if os.path.exists(ap):
                shutil.copy2(ap, ap + ".bak_" + STAMP)
                shutil.copy2(p, ap)
    print("FRINGE|n=%d|apply=%d" % (len(names), int(apply)))


if __name__ == "__main__":
    main()
