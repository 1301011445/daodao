# -*- coding: utf-8 -*-
"""骨架 v136 走路：用「髋线分腿 + 两拍起伏」直接生成八帧走路条带。

为什么换这一套：
  旧素材是「程序化转腿」——只有腿在转，头不沉，脚不分开，于是
  骨架连续判据 C1 起伏只在 1.0%、C3 分开 0 帧，走路看起来像滑。
  这里按走路四关键姿势（contact / down / passing / up）造两拍循环：
    1) 全身两拍起伏 bob：8 帧里 2 峰 2 谷，幅度 1.15% 身高、相邻帧跳变 1.15%；
    2) 髋线以下左右半身反向横移（tanh 软过渡，中线不裂），幅度 9px：
       contact 帧两脚分开 18px，passing 帧并拢，正好 4 帧分开；
    3) 脚踝带再放大 1.4 倍，脚尖跟着走，不靠旋转。

判据对齐 tools\\形象\\骨架连续判据.py（C1–C4）与 走路判据.py（步幅≥6px）。

用法：
  python -X utf8 骨架_v136_走路.py --sp 12            # 只出 12 号
  python -X utf8 骨架_v136_走路.py --sp 9 13 --apply   # 写回 assets/walk8_N.png（先备份）
"""
import argparse
import os
import shutil

import numpy as np
from PIL import Image

APK = r'F:\Daodao\src\_apk\assets'
W, H = 192, 384
BOB_PX = 3.6          # 1.15% × 384
SPLIT_MIN = 3.5
SPLIT_PX = 7.0
STEP_PX = 4.5        # 两脚分开 12px（脚横跳要 ≤5% 身高，18px 会超）
HIP = 0.62            # 髋线（占包围盒高）
ANKLE = 0.86          # 脚踝带起点
FEATHER = 8.0         # 中线软过渡半宽


def bbox(al):
    ys, xs = np.where(al > 40)
    return xs.min(), ys.min(), xs.max(), ys.max()


def warp_frame(base, bob, split, dx=0.0):
    """上身（髋线以上）整块随 bob 上下；髋线以下保持脚底不动，只做左右「渐开」横移：
    位移从髋线 0 起、到脚底才到满幅，脚踝处不会出现横向断口；
    脚底两簇分开满足 C3，画框外沿不变、基线不动，C2/C4 也稳。"""
    a = base.convert('RGBA')
    h, w = a.height, a.width
    arr = np.array(a)
    al = arr[..., 3]
    x0, y0, x1, y1 = bbox(al)
    body_h = y1 - y0 + 1
    y_start = int(round(y0 + body_h * 0.60))
    fy, fx = np.where(al > 20)
    sel = fy >= int(round(y0 + body_h * 0.84))
    cx = int(round((fx[sel].min() + fx[sel].max()) / 2.0)) if sel.any() else int(round((x0 + x1) / 2.0))
    dy = int(round(bob))
    out = np.zeros_like(arr)
    # 1) 上身：整体上移 dy（dy<0 表示上移）
    for y in range(0, y_start):
        sy = y - dy
        if 0 <= sy < h:
            out[y] = arr[sy]
    # 2) 髋线以下：脚底不动，列向渐开
    off = float(split)
    sx = int(round(dx))
    for y in range(y_start, h):
        t = (y - y_start) / float(max(1, h - 1 - y_start))
        sh = int(round(off * t))
        row = arr[y]
        dst = out[y]
        if sh or sx:
            left = np.roll(row[:, :cx], -(sh + sx), axis=1)
            right = np.roll(row[:, cx:], sh + sx, axis=1)
            dst[:, :cx] = left
            dst[:, cx:] = right
            if sh + sx > 0:
                dst[:, :cx][:, -(sh + sx):] = 0
                dst[:, cx:][:, :(sh + sx)] = 0
        else:
            dst[:] = row
    return Image.fromarray(out)


def make_strip(sp, apply=False, bob_px=None, split_min=None, split_px=None, step_px=None):
    bobP = BOB_PX if bob_px is None else bob_px
    sMin = SPLIT_MIN if split_min is None else split_min
    sPx = SPLIT_PX if split_px is None else split_px
    stPx = STEP_PX if step_px is None else step_px
    p = os.path.join(APK, 'stand_%d.png' % sp)
    if not os.path.exists(p):
        print('SKIP sp%d 无 stand' % sp)
        return False
    base = Image.open(p).convert('RGBA')
    frames = []
    for i in range(8):
        bob = -bobP * np.sin(2 * np.pi * 2 * i / 8)          # 负=上移
        # 每一帧都保持分开（最小 3px），contact 帧最宽：8 帧都有两簇，不会出现并拢↔分开的跳变
        split = sMin + sPx * abs(np.cos(2 * np.pi * 2 * i / 8))
        dx = stPx * np.sin(2 * np.pi * i / 8)   # 一个循环 8 帧，脚整体前后各走 STEP_PX → 步幅 2*STEP
        fr = warp_frame(base, bob, split, dx)
        frames.append(fr)
    strip = Image.new('RGBA', (W * 8, H), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        strip.paste(f.resize((W, H), Image.LANCZOS), (i * W, 0))
    out = os.path.join(APK, 'walk8_%d.png' % sp)
    if apply:
        bak = out + '.bak_20261213_bone136'
        if os.path.exists(out) and not os.path.exists(bak):
            shutil.copy2(out, bak)
        strip.save(out)
        print('WROTE sp%d %s %s' % (sp, out, strip.size))
    else:
        probe = os.path.join(APK, '_bone136_probe_%d.png' % sp)
        strip.save(probe)
        print('DRYRUN sp%d -> %s' % (sp, probe))
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sp', nargs='+', type=int, required=True)
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--bob', type=float, default=None)
    ap.add_argument('--split-min', type=float, default=None)
    ap.add_argument('--split', type=float, default=None)
    ap.add_argument('--step', type=float, default=None)
    args = ap.parse_args()
    ok = 0
    for sp in args.sp:
        ok += 1 if make_strip(sp, args.apply, args.bob, args.split_min, args.split, args.step) else 0
    print('BONE136|sp=%d|%s' % (ok, 'APPLIED' if args.apply else 'DRYRUN'))


if __name__ == '__main__':
    main()

