# -*- coding: utf-8 -*-
"""少年立绘重制 v1（2026-12-20 形象轮）：v70 高清站姿 1256x1877 → 运行时规格 192x384。

旧 assets/stand_12.png 只有 77x299（同批大部队体高 361–364，少年矮 63px；清晰度 lap 24.26 不过线），
且源图 v70 少年_站姿 的白衬衫肩线/袖口有一圈撕口状锯齿（白衬衫白底抠图留下的缺口）。
做法：
  1) 修锯齿：alpha>=128 的轮廓在 y 300..820（领口到袖口段）做半径 12 的闭运算，
     新增像素取最近不透明像素的 RGB、alpha=255 —— 只补不打磨，其它部位一律不动；
  2) 取 alpha>=40 主体框，体高归一 362（与 sp0–7/11 同规格），水平居中，脚底基线 374；
用法：python3 重制少年立绘.py <v70站姿源PNG> <输出192x384 PNG>
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

W, H, BODY_H, BASE_Y = 192, 384, 362, 374
CLOSE_R = 12
REPAIR_Y0, REPAIR_Y1 = 300, 820


def repair_teeth(im):
    a = np.asarray(im).copy()
    m = a[..., 3] >= 128
    y, x = np.ogrid[-CLOSE_R:CLOSE_R + 1, -CLOSE_R:CLOSE_R + 1]
    disk = (x * x + y * y) <= CLOSE_R * CLOSE_R
    cl = ndimage.binary_closing(np.pad(m, CLOSE_R, mode="constant"), structure=disk)[CLOSE_R:-CLOSE_R, CLOSE_R:-CLOSE_R]
    add = cl & ~m
    band = np.zeros_like(add)
    band[REPAIR_Y0:REPAIR_Y1, :] = True
    add &= band
    ind = ndimage.distance_transform_edt(~m, return_distances=False, return_indices=True)
    rgb = a[..., :3][ind[0], ind[1]]
    a[add, :3] = rgb[add]
    a[add, 3] = 255
    return Image.fromarray(a, "RGBA"), int(add.sum())


def main():
    src, dst = sys.argv[1], sys.argv[2]
    im = Image.open(src).convert("RGBA")
    im, nadd = repair_teeth(im)
    a = np.asarray(im)
    ys, xs = np.where(a[..., 3] >= 40)
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()) + 1, int(ys.min()), int(ys.max()) + 1
    body = im.crop((x0, y0, x1, y1))
    bw, bh = body.size
    nw = max(1, int(round(bw * BODY_H / float(bh))))
    body = body.resize((nw, BODY_H), Image.LANCZOS)
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.alpha_composite(body, ((W - nw) // 2, BASE_Y - (BODY_H - 1)))
    canvas.save(dst, optimize=True)
    print("修锯齿补 %d 像素；源主体 %dx%d → 新主体 %dx%d，贴 (x=%d, y=%d..%d) → %s" % (
        nadd, bw, bh, nw, BODY_H, (W - nw) // 2, BASE_Y - (BODY_H - 1), BASE_Y, dst))


if __name__ == "__main__":
    main()