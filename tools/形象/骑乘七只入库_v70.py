# 程序版本：v1.0 | 2026-12-14 | 7 只侧身/Q 版骑乘图统一为 3/4 跨坐 + 统一画布
# -*- coding: utf-8 -*-
"""ridef_<sp>.png 重做入库（0/1/3/4/6/7/8）

问题：这 7 张原图要么是纯侧身剪影（只露一条腿，违背「跨坐、两腿分在坐骑两侧」），
要么是 Q 版幼态（3 熊猫少女、4 恐龙少女，人小马大）。已用同人设参考图重绘为
3/4 前侧跨坐，马头朝画面左侧。

口径（与 骑乘规范_v70.py 一致）：
  1) 画布统一 810x821（程序按图高算显示大小）
  2) 内容高 = 0.965 * 821 = 792，底对齐，水平居中
  3) 四边留白 >= 1px，马蹄不被裁

用法：
  E:\\Python313\\python.exe -X utf8 骑乘七只入库_v70.py --check
  E:\\Python313\\python.exe -X utf8 骑乘七只入库_v70.py
尾行 RIDE7|checks=N|pass=P|fail=F|PASS/FAIL
"""
import os
import sys
import shutil
import datetime

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = r"F:\Daodao"
SIDE = os.path.join(ROOT, r"形象\v70\ride70\_side")
BUNDLE = os.path.join(ROOT, r"src\桌面分身\_bundle")
ASSETS = os.path.join(ROOT, r"src\_apk\assets")
CW, CH, FILL = 810, 821, 0.965
SP = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
CHECK_ONLY = "--check" in sys.argv
STAMP = datetime.datetime.now().strftime("%Y%m%d_%H%M")


def cut_white(im):
    a = np.asarray(im.convert("RGBA")).copy()
    rgb = a[:, :, :3].astype(np.int16)
    nw = (rgb[:, :, 0] > 238) & (rgb[:, :, 1] > 238) & (rgb[:, :, 2] > 238)
    lab, n = ndimage.label(nw, structure=np.ones((3, 3)))
    ids = set(lab[0, :]) | set(lab[-1, :]) | set(lab[:, 0]) | set(lab[:, -1])
    ids.discard(0)
    a[np.isin(lab, list(ids)), 3] = 0
    solid = (a[:, :, 3] >= 128)
    al = Image.fromarray((solid * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
    a[:, :, 3] = np.asarray(al)
    return Image.fromarray(a, "RGBA")


def build(sp):
    src = os.path.join(SIDE, "new_%d.png" % sp)
    if not os.path.exists(src):
        return False, "缺源图 new_%d.png" % sp
    im = cut_white(Image.open(src).convert("RGBA"))
    bb = im.split()[3].getbbox()
    if not bb:
        return False, "抠图后全透明"
    crop = im.crop(bb)
    th = int(round(CH * FILL))
    nw = int(round(crop.width * th / float(crop.height)))
    if nw > CW - 2:
        nw = CW - 2
        th = int(round(crop.height * nw / float(crop.width)))
    body = crop.resize((nw, th), Image.LANCZOS)
    out = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    px, py = (CW - nw) // 2, CH - th
    out.paste(body, (px, py), body)

    ob = out.split()[3].getbbox()
    L, T, R, B = ob[0], ob[1], CW - ob[2], CH - ob[3]
    ok = (L >= 1 and T >= 1 and R >= 1 and B <= 2)
    note = "内容%dx%d 占比%.3f 留白 L%d T%d R%d B%d" % (ob[2] - ob[0], ob[3] - ob[1], th / float(CH), L, T, R, B)
    if not CHECK_ONLY and ok:
        for p in (os.path.join(BUNDLE, "ridef_%d.png" % sp), os.path.join(ASSETS, "ridef_%d.png" % sp)):
            if os.path.exists(p) and not os.path.exists(p + ".bak_ride7_" + STAMP):
                shutil.copy2(p, p + ".bak_ride7_" + STAMP)
        out.save(os.path.join(BUNDLE, "ridef_%d.png" % sp), "PNG", optimize=True)
        ap = os.path.join(ASSETS, "ridef_%d.png" % sp)
        if os.path.exists(os.path.dirname(ap)):
            out.save(ap, "PNG", optimize=True)
    return ok, note


def main():
    res = [(sp,) + build(sp) for sp in SP]
    fail = [r for r in res if not r[1]]
    for sp, ok, note in res:
        print(("PASS " if ok else "FAIL ") + "ridef_%d " % sp + note)
    print("RIDE7|checks=%d|pass=%d|fail=%d|%s" % (len(res), len(res) - len(fail), len(fail), "PASS" if not fail else "FAIL"))
    return 0 if not fail else 1


if __name__ == "__main__":
    sys.exit(main())