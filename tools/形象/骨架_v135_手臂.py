# -*- coding: utf-8 -*-
"""骨架 v135：给骨链补两条手臂骨（肩点定位 + 绕肩刚性旋转 + 挖洞回填）。

为什么要另走一套：pet.cs 现在手臂跟躯干同一条横带一起推，是因为「把肩到腰切成左右两半
分别往外推」会在躯干中间裂一道缝。缝的根子在于推的是像素条，两侧条带被推向不同方向、中间没东西补。
这里改成「像人偶一样把整条手臂当刚体绕肩转」，躯干像素一个都不碰，缝自然不存在；
手臂让开后底下露出来的洞，用同一行靠里的像素横向拉伸补上（同色衣料看不出）。

判据见 骨架手臂判据.py：躯干零改动、轮廓不破、接缝色差、肩点对称、不越画布。

用法：python 骨架_v135_手臂.py --sp 5 --ang -14 0 14
"""
import argparse
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BUN = r'F:\Daodao\src\桌面分身\_bundle'
OUTDIR = r'F:\Daodao\形象\_骨架135'


def sil_mask(im, th=128):
    return np.asarray(im.convert('RGBA'))[:, :, 3] >= th


def row_edges(m, y):
    xs = np.where(m[y])[0]
    if xs.size == 0:
        return None
    return int(xs.min()), int(xs.max())


def find_shoulder(m, fy_shoulder=0.62):
    """肩线不用「最宽那一行」找——那会把垂下的手/胯当成肩（实测 5 号最宽在 0.52 的手上）。
    骨链 rigY 的 0.62 就是从脚底往上 62% 的胸/肩带，直接沿用同一套口径。"""
    ys, xs = np.where(m)
    y0, y1 = ys.min(), ys.max()
    h = y1 - y0 + 1
    y_sh = int(y1 - h * fy_shoulder)
    e = row_edges(m, y_sh)
    inset = max(3, int((e[1] - e[0] + 1) * 0.10))
    return y_sh, (e[0] + inset, y_sh), (e[1] - inset, y_sh), e[1] - e[0] + 1


def arm_mask(m, y_sh, x_in, side, band_ratio=0.20, fy_top=0.62, fy_bot=0.44):
    """从肩线往下到腹部的近轮廓条带；上下两端各 15% 高度羽化，肩与手都不会被扯开。"""
    ys, xs = np.where(m)
    y0, y1 = ys.min(), ys.max()
    h = y1 - y0 + 1
    y_b = int(y1 - h * fy_bot)
    W = m.shape[1]
    mk = np.zeros_like(m, dtype=np.float32)
    span = max(1, y_b - y_sh)
    for y in range(y_sh, y_b + 1):
        e = row_edges(m, y)
        if not e:
            continue
        rw = e[1] - e[0] + 1
        band = max(5, int(rw * band_ratio))
        fade = max(2, int(band * 0.35))
        t = (y - y_sh) / span
        wsh = 1.0 if 0.15 <= t <= 0.85 else (t / 0.15 if t < 0.15 else (1 - t) / 0.15)
        wsh = max(0.0, min(1.0, wsh))
        for i in range(band):
            x = (e[1] - i) if side > 0 else (e[0] + i)
            if x < 0 or x >= W or not m[y, x]:
                continue
            wgt = (1.0 if i < band - fade else (band - i) / fade) * wsh
            mk[y, x] = max(mk[y, x], wgt)
    return np.clip(mk, 0, 1)


def fill_hole(rgb, alpha, hole):
    """洞 = 手臂让开后露出来的空；用同一行靠里的像素横向拉伸补。"""
    out = rgb.copy()
    H, W = alpha.shape
    for y in range(H):
        row = np.where(hole[y])[0]
        if row.size == 0:
            continue
        xs = np.where(alpha[y])[0]
        if xs.size == 0:
            continue
        for x in row:
            # 往中线方向找一个不透明、且不在洞里的像素
            step = -1 if x > (xs.min() + xs.max()) / 2 else 1
            xx = x
            for _ in range(40):
                xx += step
                if xx < 0 or xx >= W:
                    break
                if alpha[y, xx] and not hole[y, xx]:
                    out[y, x] = out[y, xx]
                    break
    return out


def rotate_about(patch, pivot, deg):
    """把 patch 绕 pivot 旋转 deg 度，返回同尺寸 RGBA（用逆变换 + 双线性）。"""
    from PIL import Image as I
    w, h = patch.size
    px, py = pivot
    im = patch.convert('RGBA')
    # PIL rotate 以图像中心为轴，先换成以 pivot 为轴：平移到 pivot 在中心，转，再平移回去
    canvas = I.new('RGBA', (w, h), (0, 0, 0, 0))
    canvas.paste(im, (0, 0))
    a = im.transform((w, h), I.AFFINE,
                     (np.cos(np.deg2rad(deg)), np.sin(np.deg2rad(deg)),
                      px - np.cos(np.deg2rad(deg)) * px - np.sin(np.deg2rad(deg)) * py,
                      -np.sin(np.deg2rad(deg)), np.cos(np.deg2rad(deg)),
                      py + np.sin(np.deg2rad(deg)) * px - np.cos(np.deg2rad(deg)) * py),
                     resample=I.BICUBIC)
    return a


def one(sp, ang, tag='r'):
    base = Image.open(os.path.join(BUN, 'face_%d.png' % sp)).convert('RGBA')
    m = sil_mask(base)
    y_sh, pL, pR, wide = find_shoulder(m)
    side = 1 if tag == 'r' else -1
    pivot = pR if side > 0 else pL
    mk = arm_mask(m, y_sh, pivot[0], side)

    # 手臂层：原图像素 × 蒙版
    arr = np.asarray(base).astype(np.float32)
    arm_a = arr[:, :, 3] * mk
    arm = Image.fromarray(np.dstack([arr[:, :, :3], arm_a]).astype(np.uint8), 'RGBA')
    arm_rot = rotate_about(arm, pivot, ang)

    # 挖掉原位手臂 → 回填 → 再叠旋转后的手臂
    body = arr.copy()
    hole = mk > 0.05
    rgb = fill_hole(body[:, :, :3].astype(np.uint8), m, hole)
    body_img = Image.fromarray(np.dstack([rgb, (m * 255).astype(np.uint8)]).astype(np.uint8), 'RGBA')
    out = Image.alpha_composite(body_img, arm_rot)
    os.makedirs(OUTDIR, exist_ok=True)
    p = os.path.join(OUTDIR, 'sp%d_%s_%+d.png' % (sp, tag, ang))
    out.save(p)
    return out, p, dict(y_sh=y_sh, pivot=pivot, wide=wide, hole=int(hole.sum()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sp', type=int, default=5)
    ap.add_argument('--ang', type=float, nargs='+', default=[-14, 0, 14])
    a = ap.parse_args()
    outs = []
    for ang in a.ang:
        im, p, info = one(a.sp, ang)
        outs.append(im)
        print('ARM|sp=%d|ang=%+.0f|肩线y=%d|肩点=%s|肩宽=%d|臂区=%dpx|%s'
              % (a.sp, ang, info['y_sh'], info['pivot'], info['wide'], info['hole'], p))
    # 预览：三帧横排 + 裁到人物
    H = 420
    s = Image.new('RGBA', (sum(int(i.width * H / i.height) for i in outs) + 8 * (len(outs) + 1), H + 16), (236, 239, 243, 255))
    x = 8
    for im in outs:
        c = im.resize((int(im.width * H / im.height), H), Image.LANCZOS)
        s.alpha_composite(c, (x, 8))
        x += c.width + 8
    q = os.path.join(r'F:\Daodao\形象', '_骨架135_sp%d.png' % a.sp)
    s.convert('RGB').save(q)
    print('PREVIEW|' + q)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
