# 程序版本：v1.2 | 2026-12-14 | 改用连通域抠白（floodfill 遇黑边/描边会 0% 命中）+ alpha 内缩 1px 去白晕
# -*- coding: utf-8 -*-
"""v70 形象站姿图处理与量化

v1.0/v1.1 的坑：模型出图有两种坏底——黑底（RGB 全 0、alpha 255）与白底带描边。
ImageDraw.floodfill 遇到边框/描边立刻被挡死，实测只填了 9 个像素（0.0%）。
v1.2 改成连通域：

  1) near_white 二值 → scipy.ndimage.label 8 连通
  2) 只把「接触画布边缘」的连通域当背景，置 alpha=0
     （白衬衫被身体包住、不接触边缘，所以不会被误吃）
  3) alpha 内缩 1px 再羽化 0.6px，压掉人物轮廓外那圈白晕
  4) 量化 A1 头身比（颈部最窄法 + 头宽法交叉）与 A6 留白

用法：
  E:\\Python313\\python.exe -X utf8 v70_处理.py           # 处理 + 量化
  E:\\Python313\\python.exe -X utf8 v70_处理.py --check    # 只量化
"""
import os
import sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

DIR = r"F:\Daodao\形象\v70"
FILES = ["少女_站姿_v70.png", "少年_站姿_v70.png"]


def cut_white_connected(im):
    a = np.asarray(im.convert("RGBA")).copy()
    al = a[:, :, 3]
    if int((al < 250).mean() * 100) > 5:
        return Image.fromarray(a, "RGBA"), "已是透明底"
    rgb = a[:, :, :3].astype(np.int16)
    near_white = (rgb[:, :, 0] > 238) & (rgb[:, :, 1] > 238) & (rgb[:, :, 2] > 238)
    lab, n = ndimage.label(near_white, structure=np.ones((3, 3)))
    edge_ids = set(lab[0, :]) | set(lab[-1, :]) | set(lab[:, 0]) | set(lab[:, -1])
    edge_ids.discard(0)
    bg = np.isin(lab, list(edge_ids))
    a[bg, 3] = 0
    # 内缩 1px：把人物轮廓外的半透明白边吃掉
    solid = (a[:, :, 3] >= 128)
    if solid.any():
        solid = ndimage.binary_erosion(solid, np.ones((3, 3)), 1)
    out_al = Image.fromarray((solid * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
    a[:, :, 3] = np.asarray(out_al)
    share = float(bg.mean() * 100)
    return Image.fromarray(a, "RGBA"), "连通域去底 %.1f%%（%d 个域）" % (share, n)


def measure(im):
    a = np.asarray(im.convert("RGBA"))
    m = a[:, :, 3] >= 200
    if not m.any():
        return None
    ys, xs = np.where(m)
    x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())
    H, W = y1 - y0 + 1, x1 - x0 + 1
    pad = dict(L=x0, T=y0, R=a.shape[1] - 1 - x1, B=a.shape[0] - 1 - y1)
    widths = []
    for y in range(y0 + int(H * 0.10), max(y0 + int(H * 0.10) + 2, y0 + int(H * 0.30))):
        row = np.where(m[y])[0]
        widths.append((int(row.max() - row.min() + 1), y) if len(row) else (10 ** 6, y))
    neckw, necky = min(widths)
    headh = necky - y0 + 1
    ratio = H / headh if headh > 0 else 0
    hw = 0
    for y in range(y0, y0 + int(H * 0.20)):
        row = np.where(m[y])[0]
        if len(row):
            hw = max(hw, int(row.max() - row.min() + 1))
    ratio_w = H / (hw * 1.05) if hw else 0
    return dict(size=(a.shape[1], a.shape[0]), body=(W, H), pad=pad,
                headh=headh, neckw=neckw, ratio=ratio, ratio_w=ratio_w)


def main():
    check = "--check" in sys.argv
    ok = True
    for n in FILES:
        p = os.path.join(DIR, n)
        if not os.path.exists(p):
            print("缺图", p)
            ok = False
            continue
        if check:
            im, note = Image.open(p).convert("RGBA"), "仅检查"
        else:
            im, note = cut_white_connected(Image.open(p).convert("RGBA"))
            im.save(p)
        r = measure(im)
        if r is None:
            print("FAIL", n, "全透明")
            ok = False
            continue
        a1 = 6.5 <= r["ratio"] <= 8.0
        a6 = min(r["pad"].values()) >= 1 and r["pad"]["B"] >= 4
        ok = ok and a1 and a6
        print("%s | %s" % (n, note))
        print("   画布 %dx%d 人物 %dx%d 留白 L%d T%d R%d B%d" %
              (r["size"][0], r["size"][1], r["body"][0], r["body"][1],
               r["pad"]["L"], r["pad"]["T"], r["pad"]["R"], r["pad"]["B"]))
        print("   A1 颈部法=%.2f（头高 %d 颈宽 %d）头宽法=%.2f  %s" %
              (r["ratio"], r["headh"], r["neckw"], r["ratio_w"], "PASS" if a1 else "FAIL"))
        print("   A6 四边≥1 脚底≥4  %s" % ("PASS" if a6 else "FAIL"))
    print("V70|checks=2|%s" % ("PASS" if ok else "FAIL"))


if __name__ == "__main__":
    main()