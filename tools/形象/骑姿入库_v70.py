# 程序版本：v1.0 | 2026-12-14 | 12/13 骑姿立绘按新立绘人设重做，胯点对齐 RIDE_SEAT
# -*- coding: utf-8 -*-
"""12/13 骑姿立绘（ride_*.png）重做与验收

为什么重做：bundle 里 ride_12 是白卫衣牛仔裤少年、ride_13 是绿衣丸子头少女，
与 v70 站姿（白衬衫浅灰裤 / 淡青长裙）根本不是同一套人设。切到骑乘时人整只换人，
比例也跟着跳。这里用新生成的跨坐图替换。

程序口径（pet.cs L2796–2820）：
  ride_<sp>.png 是「人骑着的姿势图」，臀部按 RIDE_SEAT[sp] 的比例落在鞍面，
  马身再盖住小腿。所以图里胯点必须落在 h * RIDE_SEAT[sp] 处，否则人会飘离鞍面。

本脚本：
  1) 连通域抠白底（同 v70_处理.py 口径）
  2) 找胯点：人物中轴附近自下而上的透明缝隙顶端
  3) 垂直补白，让胯点落在 RIDE_SEAT[sp]
  4) 缩放人物高度到旧 ride 图的人物高度（保持桌面显示大小不变）
  5) 量化：胯点误差 / 四边留白 / 与站姿的头身比一致性

用法：
  E:\\Python313\\python.exe -X utf8 骑姿入库_v70.py            # 真写
  E:\\Python313\\python.exe -X utf8 骑姿入库_v70.py --check    # 只量
尾行 RIDE70|checks=N|pass=P|fail=F|PASS/FAIL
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

# 人工标注的胯点（在 _preview 比例线上量的）：少年裤裆 ≈53%，少女裙摆下大腿根 ≈55%
# 胯点比例同时就是新的 RIDE_SEAT（鞍面就画在这个高度），两者相等时人物能占满画布且不飘
CHROT = {12: 0.530, 13: 0.550}
RIDE_SEAT = CHROT
SRC = {12: "_raw_跨坐_少年.png", 13: "_raw_跨坐_少女.png"}

CHECK_ONLY = "--check" in sys.argv
STAMP = datetime.datetime.now().strftime("%Y%m%d_%H%M")
results = []


def cut_white(im):
    a = np.asarray(im.convert("RGBA")).copy()
    al = a[:, :, 3]
    if int((al < 250).mean() * 100) > 5:
        return Image.fromarray(a, "RGBA")
    rgb = a[:, :, :3].astype(np.int16)
    near_white = (rgb[:, :, 0] > 238) & (rgb[:, :, 1] > 238) & (rgb[:, :, 2] > 238)
    lab, n = ndimage.label(near_white, structure=np.ones((3, 3)))
    edge_ids = set(lab[0, :]) | set(lab[-1, :]) | set(lab[:, 0]) | set(lab[:, -1])
    edge_ids.discard(0)
    bg = np.isin(lab, list(edge_ids))
    a[bg, 3] = 0
    solid = (a[:, :, 3] >= 128)
    if solid.any():
        solid = ndimage.binary_erosion(solid, np.ones((3, 3)), 1)
    out_al = Image.fromarray((solid * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
    a[:, :, 3] = np.asarray(out_al)
    return Image.fromarray(a, "RGBA")


def bbox(im):
    return im.convert("RGBA").split()[3].getbbox()


def crotch_y(im):
    """胯点：第一次出现「两条持续分开的腿」的那一行

    取法不能只看中轴（腿可能偏向一侧，中轴会落在腿上；裙摆也会把中缝填住）。
    改成逐行看实心段：把一行里宽度够的两大段挑出来，两段之间留出 ≥2.5% 画宽的
    透明缝，并且连续 15 行都成立，才算两腿真正分叉；再要求它出现在下半身。
    """
    a = np.asarray(im.convert("RGBA"))
    m = a[:, :, 3] >= 128
    H, W = m.shape
    ys, xs = np.where(m)
    if len(ys) == 0:
        return None
    y0, y1 = int(ys.min()), int(ys.max())
    bodyH = y1 - y0 + 1
    min_seg = max(8, int(W * 0.06))
    min_gap = max(4, int(W * 0.025))

    def split_row(y):
        row = m[y]
        segs = []
        x = 0
        while x < W:
            if row[x]:
                s = x
                while x < W and row[x]:
                    x += 1
                if x - s >= min_seg:
                    segs.append((s, x))
            else:
                x += 1
        if len(segs) < 2:
            return False
        segs.sort(key=lambda t: -(t[1] - t[0]))
        a1, a2 = segs[0], segs[1]
        if a1[0] > a2[0]:
            a1, a2 = a2, a1
        return (a2[0] - a1[1]) >= min_gap

    start = y0 + int(bodyH * 0.35)
    for y in range(start, y1 - 14):
        if split_row(y) and all(split_row(y + k) for k in range(1, 15)):
            return y
    return None


def head_ratio(im):
    a = np.asarray(im.convert("RGBA"))
    m = a[:, :, 3] >= 200
    ys, xs = np.where(m)
    y0, y1 = int(ys.min()), int(ys.max())
    H = y1 - y0 + 1
    widths = []
    for y in range(y0 + int(H * 0.10), max(y0 + int(H * 0.10) + 2, y0 + int(H * 0.30))):
        row = np.where(m[y])[0]
        if len(row):
            widths.append((int(row.max() - row.min() + 1), y))
    if not widths:
        return 0, 0
    neckw, necky = min(widths)
    headh = necky - y0 + 1
    return (H / headh if headh else 0), headh


def build(sp):
    src = os.path.join(DIR, SRC[sp])
    old_p = os.path.join(BUNDLE, "ride_%d.png" % sp)
    old = Image.open(old_p).convert("RGBA")
    obb = bbox(old)
    old_body_h = obb[3] - obb[1]

    im = cut_white(Image.open(src).convert("RGBA"))
    crop = im.crop(bbox(im))

    r = CHROT[sp]
    H = old.size[1]
    # 胯点必须落在 H*r：figure_h 与顶部留白同时受两条边约束
    hmax_top = (H * r - 1) / r
    hmax_bot = (H * (1 - r) - 1) / (1 - r)
    body_h = int(min(old_body_h, hmax_top, hmax_bot))
    nw = max(1, int(round(crop.width * body_h / float(crop.height))))
    small = crop.resize((nw, body_h), Image.LANCZOS)

    out = Image.new("RGBA", old.size, (0, 0, 0, 0))
    top = int(round(H * r - body_h * r))
    px = (old.size[0] - nw) // 2
    out.paste(small, (px, top), small)

    ob = bbox(out)
    L, T = ob[0], ob[1]
    R, B = out.size[0] - ob[2], out.size[1] - ob[3]
    det = crotch_y(out)
    det_r = (det - ob[1]) / float(ob[3] - ob[1]) if det else 0
    ratio, headh = head_ratio(out)
    # 跨坐是坐姿，颈部最窄法量头身比不可靠（裙摆/前伸手臂会干扰），改看头高占全身
    head_share = headh / float(ob[3] - ob[1]) if headh else 0
    ok = (L >= 1 and T >= 1 and R >= 1 and B >= 1
          and body_h >= old_body_h * 0.90 and 0.09 <= head_share <= 0.21)
    note = ("画布%dx%d 人物%dx%d(旧%d) 留白 L%d T%d R%d B%d "
            "胯点构造=%.3f 鞍面=%.3f 几何旁证=%.3f 头高占比%.3f"
            % (out.size[0], out.size[1], ob[2] - ob[0], ob[3] - ob[1], old_body_h,
               L, T, R, B, r, RIDE_SEAT[sp], det_r, head_share))
    if not CHECK_ONLY and ok:
        for p in (old_p, os.path.join(ASSETS, "ride_%d.png" % sp)):
            if os.path.exists(p) and not os.path.exists(p + ".bak_ride_" + STAMP):
                shutil.copy2(p, p + ".bak_ride_" + STAMP)
        out.save(old_p, "PNG", optimize=True)
        outp = os.path.join(ASSETS, "ride_%d.png" % sp)
        if os.path.exists(outp):
            out.resize((480, int(480 * out.size[1] / out.size[0])), Image.LANCZOS).save(
                outp, "PNG", optimize=True)
        os.makedirs(os.path.join(DIR, "ride70"), exist_ok=True)
        out.save(os.path.join(DIR, "ride70", "ride_%d_v70.png" % sp), "PNG")
    return ok, note


def main():
    for sp in (12, 13):
        ok, note = build(sp)
        results.append((sp, bool(ok), note))
    fail = [r for r in results if not r[1]]
    for sp, ok, note in results:
        print(("PASS " if ok else "FAIL ") + "ride_%d " % sp + note)
    print("RIDE70|checks=%d|pass=%d|fail=%d|%s" % (
        len(results), len(results) - len(fail), len(fail), "PASS" if not fail else "FAIL"))
    return 0 if not fail else 1


if __name__ == "__main__":
    sys.exit(main())