# -*- coding: utf-8 -*-
"""骨架 v140 走路（高清 _bundle 逐帧版）。

v139 只写到 src\\_apk\\assets 的 192x384 条带，桌面 _bundle 里的高清逐帧没动，
形象评审 A8 读的是 _bundle\\walk8_<sp>_<i>.png，所以分数没变。
v140 换成高清逐帧：
  1) 以现有 walk8_<sp>_1.png 为底（保住画布/脚底位置）；
  2) 髋线以上整块随 bob 上下（不横移 → 头漂=0）；
  3) 髋线以下整块横移 dx（单脚位移），抬脚那半再竖向上抬 lift 像素；
  4) 输出 8 帧回 _bundle，并另存 192x384 条带到 _apk\\assets。
只用现有工具：numpy + PIL，判据与形象评审 A8 同口径。
"""
import os
import shutil
import sys

import numpy as np
from PIL import Image

BUN = r'F:\Daodao\src\桌面分身\_bundle'
APK = r'F:\Daodao\src\_apk\assets'
BAK = os.path.join(BUN, '_bak_20261216_v140')
STRIP = (192, 384)


def bbox(al, thr=40):
    ys, xs = np.where(al > thr)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def frame(base, bob, lift, dx, side):
    """side=+1 抬右半，-1 抬左半，0 双脚着地。返回 PIL RGBA。"""
    a = base
    h, w = a.shape[:2]
    al = a[..., 3]
    x0, y0, x1, y1 = bbox(al)
    bh = y1 - y0 + 1
    y_hip = int(round(y0 + bh * 0.58))
    # 底部质心（找左右分界）
    fy, fx = np.where(al > 20)
    sel = fy >= int(round(y0 + bh * 0.86))
    cx = int(round((fx[sel].min() + fx[sel].max()) / 2.0)) if sel.any() else int(round((x0 + x1) / 2.0))

    out = np.zeros_like(a)
    by = int(round(bob))
    # 上身整块竖移（不横移）
    for y in range(0, y_hip):
        sy = y - by
        if 0 <= sy < h:
            out[y] = a[sy]

    # 下身：竖向上抬（按半边）+ 整块横移 dx
    legs = np.zeros_like(a)
    li = int(round(lift))
    for sgn, yr in ((+1, 0), (-1, 1)):   # +1 右半（图像右侧），-1 左半
        pass
    # 右半抬：x>=cx；左半抬：x<cx
    cols_right = slice(cx, w)
    cols_left = slice(0, cx)
    for y in range(y_hip, h):
        # 先竖抬
        row = a[y].copy()
        up_r = li if side == +1 else 0
        up_l = li if side == -1 else 0
        if up_r:
            sy = y + up_r
            row[cols_right] = a[sy, cols_right] if sy < h else 0
        if up_l:
            sy = y + up_l
            row[cols_left] = a[sy, cols_left] if sy < h else 0
        legs[y] = row
    sx = int(round(dx))
    if sx:
        shifted = np.zeros_like(legs)
        if sx > 0:
            shifted[:, sx:] = legs[:, :w - sx]
        else:
            shifted[:, :w + sx] = legs[:, -sx:]
        legs = shifted
    out[y_hip:h] = legs[y_hip:h]
    return Image.fromarray(out)


def seq_frames(base_arr, lift, dx, bob):
    out = []
    for i in range(8):
        bobY = bob * np.sin(2 * np.pi * 2 * i / 8)
        dxi = dx * np.sin(2 * np.pi * i / 8)
        side = (0, +1, 0, -1, 0, +1, 0, -1)[i]
        out.append(frame(base_arr, bobY, lift, dxi, side))
    return out


def measure(frames):
    """与形象评审 A8 同口径。"""
    fs = []
    for im in frames:
        a = np.asarray(im.convert('RGBA'))
        m = a[..., 3] >= 200
        if m.sum() < 50:
            return None
        ys, xs = np.where(m)
        x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())
        H = y1 - y0 + 1
        band = m[max(0, y1 - int(H * 0.10)):y1 + 1, :]
        cols = np.where(band.any(axis=0))[0]
        gaps = np.where(np.diff(cols) > 2)[0] if cols.size else np.array([])
        segs = np.split(cols, gaps + 1) if cols.size else []
        feet = [float(s.mean()) for s in segs]
        dm = m & (a[:, :, :3].max(axis=2) < 70)
        db = dm[max(0, y1 - int(H * 0.12)):y1 + 1, :]
        dc = np.where(db.any(axis=0))[0]
        dg = np.where(np.diff(dc) > 2)[0] if dc.size else np.array([])
        dsegs = np.split(dc, dg + 1) if dc.size else []
        shoes = [float(s.mean()) for s in dsegs]
        lo = m[max(0, y1 - int(H * 0.25)):y1 + 1, :]
        lc = np.where(lo.any(axis=0))[0]
        hem = float(lc.mean()) if lc.size else 0.0
        tm = m[y0:y0 + max(1, int(H * 0.25)), :]
        tc = np.where(tm.any(axis=0))[0]
        headc = float(tc.mean()) if tc.size else 0.0
        fs.append(dict(H=H, bottom=int(y1), cx=(x0 + x1) / 2.0, feet=feet, shoes=shoes, hem=hem, head=headc))
    foot_n = min(len(f['feet']) for f in fs)
    if foot_n >= 2:
        sep = [abs(f['feet'][0] - f['feet'][-1]) for f in fs]
        stride = round(max(sep) - min(sep), 1)
    else:
        cxs = [(f['feet'][0] if f['feet'] else 0) for f in fs]
        stride = round(max(cxs) - min(cxs), 1)
    shoe_n = min(len(f['shoes']) for f in fs)
    shoe_swing = 0.0
    if shoe_n >= 2:
        lx = [f['shoes'][0] for f in fs]
        rx = [f['shoes'][-1] for f in fs]
        shoe_swing = round(max(max(lx) - min(lx), max(rx) - min(rx)), 1)
    hem_swing = round(max(f['hem'] for f in fs) - min(f['hem'] for f in fs), 1)
    top_swing = round(max(f['head'] for f in fs) - min(f['head'] for f in fs), 1)
    track = ''
    if foot_n >= 2 and stride >= 6:
        track = '腿'
    elif shoe_n >= 2 and shoe_swing >= 6:
        track = '鞋'
    elif hem_swing >= 6 and top_swing <= 2.5:
        track = '摆'
    return dict(脚簇=foot_n, 步幅=stride, 鞋簇=shoe_n, 鞋摆=shoe_swing, 下摆=hem_swing,
                头漂=top_swing, 中心漂=round(max(f['cx'] for f in fs) - min(f['cx'] for f in fs), 1),
                档=track, ok=(track != '' and top_swing <= 2.5))


def main():
    sps = [int(x) for x in sys.argv[1:] if x.lstrip('-').isdigit() and not x.startswith('-')] or [8, 10, 11, 12, 13]
    apply = '--apply' in sys.argv
    os.makedirs(BAK, exist_ok=True)
    for sp in sps:
        p1 = os.path.join(BUN, 'walk8_%d_1.png' % sp)
        base = Image.open(p1).convert('RGBA')
        arr = np.asarray(base).copy()
        h, w = arr.shape[:2]
        al = arr[..., 3]
        x0, y0, x1, y1 = bbox(al)
        bh = y1 - y0 + 1
        best = None
        for lf in (0.015, 0.022, 0.03, 0.04, 0.05):
            for dxx in (0.0, 0.02, 0.035, 0.05, 0.065):
                lift = max(2.0, bh * lf)
                dx = w * dxx
                frs = seq_frames(arr, lift, dx, 3.0)
                m = measure(frs)
                if m is None:
                    continue
                if m['ok']:
                    key = (m['步幅'] + m['鞋摆'] + m['下摆'])
                    if best is None or key > best[0]:
                        best = (key, lift, dx, m, frs)
                    break
            if best:
                break
        if not best:
            print('FAIL sp%-2d 没有合格参数' % sp)
            continue
        _, lift, dx, m, frs = best
        print('PASS sp%-2d 档=%s 步幅=%.1f 鞋摆=%.1f 下摆=%.1f 头漂=%.1f 中心漂=%.1f lift=%.1f dx=%.1f'
              % (sp, m['档'], m['步幅'], m['鞋摆'], m['下摆'], m['头漂'], m['中心漂'], lift, dx))
        if apply:
            for i, im in enumerate(frs, 1):
                dst = os.path.join(BUN, 'walk8_%d_%d.png' % (sp, i))
                if os.path.exists(dst):
                    bk = os.path.join(BAK, os.path.basename(dst))
                    if not os.path.exists(bk):
                        shutil.copy2(dst, bk)
                im.save(dst)
            # 192x384 条带写回 _apk assets（同 v139 产物口径）
            s = Image.new('RGBA', (STRIP[0] * 8, STRIP[1]), (0, 0, 0, 0))
            for i, im in enumerate(frs):
                s.paste(im.resize(STRIP, Image.LANCZOS), (i * STRIP[0], 0))
            out = os.path.join(APK, 'walk8_%d.png' % sp)
            s.save(out)
            print('  WROTE sp%d 8 帧 + 条带' % sp)


if __name__ == '__main__':
    main()