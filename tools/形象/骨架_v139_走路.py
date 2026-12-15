# -*- coding: utf-8 -*-
"""骨架 v139 走路（修 v136/v137/v138 的撕裂 bug）。

v136 的做法是「左右半身反向 np.roll」——分腿量一大，两半在中心错位，
下半身的像素被横切成彩虹条纹（本会话实测 sp2/3/4/5/6/7/9/10/12/13 第 6~8 帧全毁）。
v139 换成「不横切、只抬脚」：
  1) 髋线以上随 bob 上下（整块平移，不切）；
  2) 髋线以下按左右半身分别「竖向上抬」lift 像素（抬脚），下缘补透明，
     支撑脚那半不动 → 底带宽度在「双脚着地」与「单脚着地」之间交替，
     W1 带宽极差自然出来，且像素不撕裂；
  3) 整体再横移 dx（正弦），给单脚位移/重心摆。

用法：
  python -X utf8 骨架_v139_走路.py --sp 2 3 4 5 6 7 9 10 12 13 --apply --lift 8 --dx 6 --bob 2.4
"""
import argparse
import importlib.util
import os
import shutil

import numpy as np
from PIL import Image

APK = r'F:\Daodao\src\_apk\assets'
W, H = 192, 384


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


judge = _load(r'F:\Daodao\tools\形象\走路步幅判据.py', 'wj')


def bbox(al):
    ys, xs = np.where(al > 40)
    return xs.min(), ys.min(), xs.max(), ys.max()


def frame(base, bob, lift, dx, side):
    """side=+1 抬右半，-1 抬左半，0 双脚着地。"""
    a = base.convert('RGBA')
    h, w = a.height, a.width
    arr = np.array(a)
    al = arr[..., 3]
    x0, y0, x1, y1 = bbox(al)
    bh = y1 - y0 + 1
    y_hip = int(round(y0 + bh * 0.60))
    fy, fx = np.where(al > 20)
    sel = fy >= int(round(y0 + bh * 0.84))
    cx = int(round((fx[sel].min() + fx[sel].max()) / 2.0)) if sel.any() else int(round((x0 + x1) / 2.0))
    by = int(round(bob))          # 正=下移
    sx = int(round(dx))
    out = np.zeros_like(arr)
    # 上身整块平移
    for y in range(0, y_hip):
        sy = y - by
        if 0 <= sy < h:
            out[y] = arr[sy]
    # 下身：左/右半各自竖向上抬 lift
    li = int(round(lift))
    for half, sgn in ((slice(0, cx), +1), (slice(cx, w), -1)):
        up = li if side == sgn else 0
        for y in range(y_hip, h):
            sy = y + up
            if sy < h:
                out[y, half] = arr[sy, half]
    # 整体横移（列内平移，超出画布直接丢，不回头填充）
    if sx:
        shifted = np.zeros_like(out)
        if sx > 0:
            shifted[:, sx:] = out[:, :w - sx]
        else:
            shifted[:, :w + sx] = out[:, -sx:]
        out = shifted
    return Image.fromarray(out)


def make_strip(sp, lift, dx, bob, apply=False):
    p = os.path.join(APK, 'stand_%d.png' % sp)
    if not os.path.exists(p):
        print('SKIP sp%d 无 stand' % sp)
        return False
    base = Image.open(p).convert('RGBA')
    frames = []
    for i in range(8):
        bobY = bob * np.sin(2 * np.pi * 2 * i / 8)                 # 两拍起伏
        dxi = dx * np.sin(2 * np.pi * i / 8)
        # 四拍换脚：0 双脚、1 抬右、2 双脚、3 抬左……
        side = (0, +1, 0, -1, 0, +1, 0, -1)[i]
        frames.append(frame(base, bobY, lift, dxi, side))
    s = Image.new('RGBA', (W * 8, H), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        s.paste(f.resize((W, H), Image.LANCZOS), (i * W, 0))
    out = os.path.join(APK, 'walk8_%d.png' % sp)
    if apply:
        for suffix in ('.bak_20261215_bone136', '.bak_20261215_bone138', '.bak_20261215_v139'):
            bak = out + suffix
            if os.path.exists(out) and not os.path.exists(bak):
                shutil.copy2(out, bak)
        s.save(out)
        print('WROTE sp%d' % sp)
    else:
        s.save(os.path.join(APK, '_v139_probe_%d.png' % sp))
        print('DRYRUN sp%d' % sp)
    return True


def score(path):
    m = judge.measure(path)
    w1 = 100.0 * m['band_range'] / m['h']
    w2 = 100.0 * m['cx_range'] / m['h']
    w4 = 100.0 * m['foot_shift'] / m['h']
    w5 = 100.0 * sum(1 for c in m['n_clusters'] if c >= 2) / max(1, len(m['n_clusters']))
    w1r = 100.0 * m['band_range'] / max(1, m['band_hi'])
    ok = (w1 >= 8.0 or w1r >= 35.0) and (max(w2, w4) >= 3.5) and (m['head_drift'] <= 0.02 * m['h'])
    return ok, (w1, w2, w4, w5, m['head_drift'], m['band_lo'], m['band_hi'], w1r)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sp', nargs='+', type=int, required=True)
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--lift', type=float, default=8)
    ap.add_argument('--dx', type=float, default=6)
    ap.add_argument('--bob', type=float, default=2.4)
    args = ap.parse_args()
    okn = 0
    for sp in args.sp:
        best = None
        for lift in [6, 8, 10, 12, 14]:
            for dx in [4, 6, 8, 10, 12]:
                make_strip(sp, lift, dx, args.bob, False)
                ok, nums = score(os.path.join(APK, '_v139_probe_%d.png' % sp))
                key = (nums[2], nums[0])
                if best is None or key > (best[1][2], best[1][0]):
                    best = (ok, nums, lift, dx)
                if ok:
                    best = (ok, nums, lift, dx)
                    break
            if best[0]:
                break
        ok, nums, lift, dx = best
        print('%s sp%-2d W1 %.1f%%/相对%.0f%%(带 %d~%d) W2 %.1f%% W4 %.1f%% 双簇 %.0f%% 头漂 %dpx lift=%s dx=%s'
              % ('PASS' if ok else 'FAIL', sp, nums[0], nums[7], nums[5], nums[6], nums[1], nums[2], nums[3], nums[4], lift, dx))
        if ok and args.apply:
            make_strip(sp, lift, dx, args.bob, True)
            okn += 1
        elif args.apply and not ok:
            print('  KEEP 原样（未达判据，不写盘）')
    print('BONE139|sp=%d|ok=%d|%s' % (len(args.sp), okn, 'APPLIED' if args.apply else 'DRYRUN'))


if __name__ == '__main__':
    main()
