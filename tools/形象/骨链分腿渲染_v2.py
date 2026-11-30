#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""骨链分腿渲染 v2：与 DaoOverlay.drawWarp() 新算式一致
  0.55–0.72 骨盆段整块轻摆；0.72 以下按左右侧 sideW 反相迈步，只抬前迈的腿
判据：K1 左右脚交替率 ≥0.75 且同抬帧=0；K2 中线横移≤1.0px；K3 相邻帧 IoU≥0.90；
     K4 单脚抬脚≤0.02h；K5 上身横移≤1.0px
输出：新16帧 GIF、新旧对比条图 PNG
"""
import os, sys, math
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = '/home/user/道'
OUT = os.path.join(ROOT, '形象', '_render_1125c')
SRC = os.path.join(ROOT, 'src/_apk/assets/walk8.png')
NF, NEW = 8, 16
WALK = 1.0
HEAD_LAG = 0.35


def frames8():
    im = Image.open(SRC).convert('RGBA')
    w = im.width // NF
    return [np.array(im.crop((i * w, 0, (i + 1) * w, im.height))).astype(np.float32) for i in range(NF)]


def plant(img, target=None):
    a = img[..., 3]
    ys, xs = np.where(a > 20)
    if target is None:
        target = img.shape[1] / 2.0
    y0, y1 = ys.min(), ys.max()
    h = y1 - y0 + 1
    seg = a[int(y0 + 0.55 * h):int(y0 + 0.75 * h)] > 20
    ys2, xs2 = np.where(seg)
    cx = xs2.mean() if len(xs2) else xs.mean()
    s = int(round(target - cx))
    if s == 0:
        return img
    out = np.zeros_like(img)
    if s > 0:
        out[:, s:] = img[:, :-s]
    else:
        out[:, :s] = img[:, -s:]
    return out


def field(hh, ww, phase, legs):
    """返回 dx,dy 网格（与 Java drawWarp 同算式），坐标 nx,ny 归一化"""
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    ny, nx = yy / (hh - 1), xx / (ww - 1)
    st = math.sin(phase)
    dx = np.zeros_like(nx)
    dy = np.zeros_like(ny)
    fan = np.clip((ny - 0.55) / 0.17, 0, 1)
    dx += 0.010 * ww * WALK * st * fan
    dy += np.where((ny > 0.55) & (ny <= 0.72), -abs(st) * 0.006 * WALK * hh * ny * ny, 0)
    if legs:
        side = np.clip((nx - 0.5) / 0.22, -1, 1)
        k = np.clip((ny - 0.72) / 0.28, 0, 1)
        leg = st * side
        dx += np.where(ny > 0.72, 0.006 * ww * WALK * leg * k, 0)
        dy += np.where(ny > 0.72, -np.maximum(0, leg) * 0.010 * hh * WALK * k, 0)
    else:
        # 旧口径：下半身单一相位（同起同落）
        k = np.clip((ny - 0.72) / 0.28, 0, 1)
        dx += np.where(ny > 0.72, 0.006 * ww * WALK * st * k, 0)
        dy += np.where(ny > 0.72, -max(0.0, st) * 0.010 * hh * WALK * k, 0)
    return dx, dy


def warp(img, phase, legs=True, iters=3):
    hh, ww = img.shape[:2]
    dx, dy = field(hh, ww, phase, legs)
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    sx, sy = xx.copy(), yy.copy()
    for _ in range(iters):
        hidx = np.clip(np.round(sy).astype(np.int32), 0, hh - 1)
        widx = np.clip(np.round(sx).astype(np.int32), 0, ww - 1)
        sx = xx - dx[hidx, widx]
        sy = yy - dy[hidx, widx]
    out = np.zeros_like(img)
    for c in range(4):
        out[..., c] = ndimage.map_coordinates(img[..., c], [sy, sx], order=1, mode='nearest')
    out[..., 3] = np.where(out[..., 3] < 12, 0, out[..., 3])
    return out


def leg_lift(img):
    """左右脚抬脚量：底段 15% 内，左半/右半各自轮廓最高点距底线的距离"""
    a = img[..., 3] > 20
    ys, xs = np.where(a)
    if len(ys) == 0:
        return 0.0, 0.0
    y1 = ys.max()
    band = a[int(y1 - 0.18 * (ys.max() - ys.min())):, :]
    hh, ww = band.shape
    mid = ww // 2
    res = []
    for part in (band[:, :mid], band[:, mid:]):
        ys2, xs2 = np.where(part)
        res.append(float(hh - 1 - ys2.min()) if len(ys2) else 0.0)
    return res[0], res[1]


def mid_x(img):
    a = img[..., 3] > 20
    ys, xs = np.where(a)
    y1 = ys.max()
    col = a[int(y1 - 0.05 * (ys.max() - ys.min())):]
    xs2 = np.where(col)[1]
    if len(xs2) == 0:
        return float('nan')
    return float(xs2.mean())


def up_x(img):
    a = img[..., 3] > 20
    ys, xs = np.where(a)
    y0, y1 = ys.min(), ys.max()
    seg = a[y0:int(y0 + 0.18 * (y1 - y0))] > 20
    ys2, xs2 = np.where(seg)
    return float(xs2.mean()) if len(xs2) else float('nan')


def iou(m1, m2):
    a, b = m1 > 20, m2 > 20
    u = (a | b).sum()
    return float((a & b).sum() / u) if u else 1.0


def compose(img, bg):
    a = img[..., 3:4] / 255.0
    return np.clip(img[..., :3] * a + np.array(bg, np.float32) * (1 - a), 0, 255).astype(np.uint8)


def main():
    os.makedirs(OUT, exist_ok=True)
    fs = [plant(f) for f in frames8()]
    base0 = mid_x(fs[0])

    seq_new, seq_old = [], []
    for i in range(NEW):
        ph = 2 * math.pi * i / NEW
        b = fs[i % NF]
        seq_new.append(warp(b, ph, legs=True))
        seq_old.append(warp(b, ph, legs=False))

    lifts = [leg_lift(f) for f in seq_new]
    lL = [v[0] for v in lifts]
    lR = [v[1] for v in lifts]
    alt = sum(1 for a, b in zip(lL, lR) if (a > 1.5) != (b > 1.5)) / NEW
    both = sum(1 for a, b in zip(lL, lR) if a > 1.5 and b > 1.5) / NEW
    lifts_old = [leg_lift(f) for f in seq_old]
    alt_old = sum(1 for a, b in zip([v[0] for v in lifts_old], [v[1] for v in lifts_old]) if (a > 1.5) != (b > 1.5)) / NEW

    m = [mid_x(f) - base0 for f in seq_new]
    u = [up_x(f) for f in seq_new]
    ious = [iou(seq_new[i][..., 3], seq_new[(i + 1) % NEW][..., 3]) for i in range(NEW)]
    hh = fs[0].shape[0]
    k1 = alt >= 0.75 and both == 0
    k2 = max(abs(v) for v in m) <= 1.0
    k3 = min(ious) >= 0.90
    k4 = max(max(lL), max(lR)) <= 0.02 * hh
    k5 = (max(u) - min(u)) <= 1.0

    print(f'K1 交替率={alt:.2f}(旧口径 {alt_old:.2f}) 同抬帧={both:.2f} {"PASS" if k1 else "FAIL"} 左抬max={max(lL):.1f} 右抬max={max(lR):.1f}')
    print(f'K2 中线横移 max={max(abs(v) for v in m):.2f}px<=1.0 {"PASS" if k2 else "FAIL"}')
    print(f'K3 相邻帧IoU 最小={min(ious):.3f}>=0.90 {"PASS" if k3 else "FAIL"}')
    print(f'K4 单脚抬脚 max={max(max(lL), max(lR)):.2f}px<= {0.02*hh:.1f} {"PASS" if k4 else "FAIL"}')
    print(f'K5 上身横移极差={max(u)-min(u):.2f}px<=1.0 {"PASS" if k5 else "FAIL"}')

    cell = (fs[0].shape[1], fs[0].shape[0])
    sheet = Image.new('RGB', (cell[0] * 4, cell[1] * 2), (26, 26, 30))
    for i in range(4):
        idx = i * 4
        for r, seq in enumerate((seq_old, seq_new)):
            pic = Image.fromarray(compose(seq[idx], (26, 26, 30))).resize(cell, Image.LANCZOS)
            sheet.paste(pic, (i * cell[0], r * cell[1]))
    sp = os.path.join(OUT, '骨链分腿_新旧对比条图.png')
    sheet.save(sp)

    gif = [Image.fromarray(compose(f, (238, 240, 244))).resize((cell[0] * 2, cell[1] * 2), Image.LANCZOS) for f in seq_new]
    gp = os.path.join(OUT, '骨链分腿_新16帧.gif')
    gif[0].save(gp, save_all=True, append_images=gif[1:], duration=80, loop=0, disposal=2)
    print('RENDER', sp, sheet.size)
    print('RENDER', gp)
    ok = all([k1, k2, k3, k4, k5])
    print('SUMMARY', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
