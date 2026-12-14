# 程序版本：v1.0 | 2026-12-14 | 12/13 人骑独角兽融合图（ridef_*）按新立绘人设重做
# -*- coding: utf-8 -*-
"""12/13 骑乘融合图（ridef_*.png）重做与验收

背景：程序优先用 ridef_<sp>.png（人+坐骑整张，遮挡与比例由模型保证），
只有没有融合图的形象才回落到 ride_ + 坐骑贴图。旧 ridef_12 是白发白衣少年、
ridef_13 是绿衣丸子头少女，与 v70 站姿不是同一套人设。

口径：
  1) 画布尺寸沿用旧 ridef 图（程序按图高算桌面显示大小，改画布就会跳尺寸）
  2) 人+马整体按高度缩放到旧内容高度，水平居中
  3) 四边留白 >= 1px，马蹄不贴边被裁

用法：
  E:\\Python313\\python.exe -X utf8 骑乘融合入库_v70.py --check
  E:\\Python313\\python.exe -X utf8 骑乘融合入库_v70.py
尾行 RIDEF70|checks=N|pass=P|fail=F|PASS/FAIL
"""
import os
import shutil
import sys
import datetime

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = r"F:\Daodao"
DIR = os.path.join(ROOT, r"形象\v70")
BUNDLE = os.path.join(ROOT, r"src\桌面分身\_bundle")
ASSETS = os.path.join(ROOT, r"src\_apk\assets")

SRC = {12: "_raw_骑兽_少年.png", 13: "_raw_骑兽_少女.png"}
CHECK_ONLY = "--check" in sys.argv
STAMP = datetime.datetime.now().strftime("%Y%m%d_%H%M")
results = []


def cut_white(im):
    a = np.asarray(im.convert("RGBA")).copy()
    if int((a[:, :, 3] < 250).mean() * 100) > 5:
        return Image.fromarray(a, "RGBA")
    rgb = a[:, :, :3].astype(np.int16)
    nw = (rgb[:, :, 0] > 238) & (rgb[:, :, 1] > 238) & (rgb[:, :, 2] > 238)
    lab, n = ndimage.label(nw, structure=np.ones((3, 3)))
    ids = set(lab[0, :]) | set(lab[-1, :]) | set(lab[:, 0]) | set(lab[:, -1])
    ids.discard(0)
    a[np.isin(lab, list(ids)), 3] = 0
    solid = (a[:, :, 3] >= 128)
    if solid.any():
        solid = ndimage.binary_erosion(solid, np.ones((3, 3)), 1)
    al = Image.fromarray((solid * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
    a[:, :, 3] = np.asarray(al)
    return Image.fromarray(a, "RGBA")


def bbox(im):
    return im.convert("RGBA").split()[3].getbbox()


def build(sp):
    old_p = os.path.join(BUNDLE, "ridef_%d.png" % sp)
    old = Image.open(old_p).convert("RGBA")
    obb = bbox(old)
    old_h = obb[3] - obb[1]
    old_w = obb[2] - obb[0]

    im = cut_white(Image.open(os.path.join(DIR, SRC[sp])).convert("RGBA"))
    crop = im.crop(bbox(im))

    W, H = old.size
    body_h = min(old_h, H - 2)
    nw = max(1, int(round(crop.width * body_h / float(crop.height))))
    if nw > W - 2:
        nw = W - 2
        body_h = max(1, int(round(crop.height * nw / float(crop.width))))
    small = crop.resize((nw, body_h), Image.LANCZOS)

    out = Image.new("RGBA", old.size, (0, 0, 0, 0))
    px = (W - nw) // 2
    # 马蹄贴旧图底部上方 1px
    py = obb[3] - body_h
    if py < 1:
        py = 1
    out.paste(small, (px, py), small)

    ob = bbox(out)
    L, T = ob[0], ob[1]
    R, B = W - ob[2], H - ob[3]
    h_ok = body_h >= old_h * 0.95
    ok = (L >= 1 and T >= 1 and R >= 1 and B >= 1 and h_ok)
    note = ("画布%dx%d 内容%dx%d(旧 %dx%d) 留白 L%d T%d R%d B%d"
            % (W, H, ob[2] - ob[0], ob[3] - ob[1], old_w, old_h, L, T, R, B))
    if not CHECK_ONLY and ok:
        for p in (old_p, os.path.join(ASSETS, "ridef_%d.png" % sp)):
            if os.path.exists(p) and not os.path.exists(p + ".bak_ridef_" + STAMP):
                shutil.copy2(p, p + ".bak_ridef_" + STAMP)
        out.save(old_p, "PNG", optimize=True)
        outp = os.path.join(ASSETS, "ridef_%d.png" % sp)
        if os.path.exists(outp):
            out.save(outp, "PNG", optimize=True)
        os.makedirs(os.path.join(DIR, "ride70"), exist_ok=True)
        out.save(os.path.join(DIR, "ride70", "ridef_%d_v70.png" % sp), "PNG")
    return ok, note


def main():
    for sp in (12, 13):
        ok, note = build(sp)
        results.append((sp, bool(ok), note))
    fail = [r for r in results if not r[1]]
    for sp, ok, note in results:
        print(("PASS " if ok else "FAIL ") + "ridef_%d " % sp + note)
    print("RIDEF70|checks=%d|pass=%d|fail=%d|%s" % (
        len(results), len(results) - len(fail), len(fail), "PASS" if not fail else "FAIL"))
    return 0 if not fail else 1


if __name__ == "__main__":
    sys.exit(main())