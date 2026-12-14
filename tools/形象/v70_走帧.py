# 程序版本：v1.1 | 2026-12-14 | face 图必须与旧图同尺寸同人物占比，否则桌面显示大小会跳；walk 帧同理
# -*- coding: utf-8 -*-
"""v70 走帧生成：同一张站姿图程序化出 8 帧 + 替换 face_N 站立图

v1.0 的错：face 直接按包围盒缩放输出（177x669 / 272x437），
而程序是按图片高度算桌面显示高度的 —— 尺寸一变，桌面上人一下子变大变小。
v1.1 改成：输出尺寸 = 旧图尺寸，人物高度 = 旧图人物高度，脚底对齐旧图脚底，
只把内容换成新高清图降采样版（同尺寸、更清晰、比例正常）。

走路帧沿用旧帧画布 286x481 / 192x384 与脚底 y=474 / 373，8 帧同源仿射，脚底不滑动。

用法：E:\\Python313\\python.exe -X utf8 v70_走帧.py 12 13
"""
import os
import sys
import numpy as np
from PIL import Image

DIR = r"F:\Daodao\形象\v70"
BUN = r"F:\Daodao\src\桌面分身\_bundle"
SRC = {12: "少年_站姿_v70.png", 13: "少女_站姿_v70.png"}

SEQ = [
    (-0.8, 1.000, 0.000),
    (-0.35, 0.999, -0.003),
    (0.3, 0.998, -0.004),
    (0.8, 1.000, -0.002),
    (0.8, 1.000, 0.000),
    (0.35, 0.999, 0.003),
    (-0.3, 0.998, 0.004),
    (-0.8, 1.000, 0.002),
]


def bbox_of(im):
    a = np.asarray(im.convert("RGBA"))
    m = a[:, :, 3] >= 200
    ys, xs = np.where(m)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def old_ref(sp, kind):
    """旧图参考：尺寸 + 人物包围盒。kind='face' 或 'walk'"""
    p = os.path.join(BUN, ("face_%d.png" % sp) if kind == "face" else ("walk8_%d_1.png" % sp))
    bak = p + ".bak_imgup2"
    if not os.path.exists(bak):
        bak = p
    im = Image.open(bak).convert("RGBA")
    return im.size, bbox_of(im)


def build(sp, out_size, ref_bbox):
    """把新高清图缩放到「人物高 = 旧人物高」，水平居中，脚底对齐旧脚底。"""
    src = Image.open(os.path.join(DIR, SRC[sp])).convert("RGBA")
    x0, y0, x1, y1 = bbox_of(src)
    crop = src.crop((x0, y0, x1 + 1, y1 + 1))
    rx0, ry0, rx1, ry1 = ref_bbox
    body_h = ry1 - ry0 + 1
    max_w = out_size[0] - 4
    scale = body_h / crop.height
    if crop.width * scale > max_w:
        scale = max_w / float(crop.width)
        body_h = max(1, int(round(crop.height * scale)))
    nw = max(1, int(round(crop.width * scale)))
    small = crop.resize((nw, body_h), Image.LANCZOS)
    canvas = Image.new("RGBA", out_size, (0, 0, 0, 0))
    # 水平居中：旧图人物偏左，若沿用旧中心会让新图贴左被裁，居中更稳
    px = (out_size[0] - nw) // 2
    py = ry1 - body_h + 1
    canvas.paste(small, (px, py), small)
    # 旋转/剪切会让内容底边浮 1~2px，这里按实测底边钉回目标脚底线
    bb2 = canvas.split()[3].getbbox()
    if bb2:
        dy = (foot_y if 'foot_y' in dir() else ry1) - bb2[3]
        if abs(dy) >= 1:
            shifted = Image.new("RGBA", out_size, (0, 0, 0, 0))
            shifted.paste(canvas, (0, dy), canvas)
            canvas = shifted
    return canvas


def affine(base, rot_deg, zoom, shear, foot_y, out_w, out_h):
    ax, ay = out_w / 2.0, foot_y
    r = np.deg2rad(rot_deg)
    c, s = np.cos(r), np.sin(r)
    sy = 1.0 / zoom
    a, b, d, e = c, -s * sy, s, c * sy
    c0 = ax - (a * ax + b * ay)
    f0 = ay - (d * ax + e * ay)
    out = base.transform((out_w, out_h), Image.AFFINE, (a, b, c0, d, e, f0),
                         resample=Image.BICUBIC)
    if abs(shear) > 1e-6:
        top = int(foot_y * 0.45)
        arr = np.asarray(out).copy()
        h = max(1, foot_y - top)
        for yy in range(top, min(foot_y, out_h)):
            dx = int(round(shear * (yy - top) / h * out_w * 0.02))
            if dx:
                row = arr[yy].copy()
                arr[yy] = 0
                if dx > 0:
                    arr[yy, dx:] = row[:-dx]
                else:
                    arr[yy, :dx] = row[-dx:]
        out = Image.fromarray(arr, "RGBA")
    return out


def main():
    sps = [int(x) for x in sys.argv[1:] if x.isdigit()] or [12, 13]
    for sp in sps:
        fsize, fbb = old_ref(sp, "face")
        face = build(sp, fsize, fbb)
        face.save(os.path.join(BUN, "face_%d.png" % sp))
        nb = bbox_of(face)
        print("sp=%d face_%d.png %dx%d 人物 %dx%d（旧 %dx%d）留白 L%d T%d R%d B%d" %
              (sp, sp, fsize[0], fsize[1], nb[2] - nb[0] + 1, nb[3] - nb[1] + 1,
               fbb[2] - fbb[0] + 1, fbb[3] - fbb[1] + 1,
               nb[0], nb[1], fsize[0] - 1 - nb[2], fsize[1] - 1 - nb[3]))

        wsize, wbb = old_ref(sp, "walk")
        foot_y = wbb[3]
        base = build(sp, wsize, wbb)
        diffs = []
        first = None
        for i, (rot, zoom, sh) in enumerate(SEQ, 1):
            f = affine(base, rot, zoom, sh, foot_y, wsize[0], wsize[1])
            f.save(os.path.join(BUN, "walk8_%d_%d.png" % (sp, i)))
            a = np.asarray(f).astype(np.int16)
            if first is None:
                first = a
            else:
                diffs.append(float((np.abs(a - first) > 30).any(axis=2).mean() * 100)
                             if a.shape == first.shape else -1)
        print("   walk8_%d_1..8 %dx%d 脚底 y=%d 帧间差异 %s" %
              (sp, wsize[0], wsize[1], foot_y, ["%.1f%%" % d for d in diffs]))


if __name__ == "__main__":
    main()