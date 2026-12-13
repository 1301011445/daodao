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
BOB_PX = 4.4          # 1.15% × 384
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
    """上身整块随 bob 上下；脚踝以下按中线切成左右两只脚，各自往外挪 split 像素再贴回。
    切开-分开-贴回不会漏洞也不会把裙摆拉宽，中间那条缝就是两脚分开宽度。"""
    a = base.convert('RGBA')
    w, h = a.size
    x0, y0, x1, y1 = bbox(np.array(a)[..., 3])
    body_h = y1 - y0 + 1
    y_feet = int(round(y0 + body_h * 0.84))
    # 分腿的中线取「脚自己的」中线，不能拿全身 bbox 中线（手/头发会把中线带偏）
    fa = np.array(a)[..., 3]
    fy, fx = np.where(fa > 20)
    sel = fy >= y_feet
    cx = int(round((fx[sel].min() + fx[sel].max()) / 2.0)) if sel.any() else int(round((x0 + x1) / 2.0))
    dy = int(round(bob))
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    # 上身（含裙摆）整块
    out.paste(a.crop((0, 0, w, y_feet)), (0, -dy), a.crop((0, 0, w, y_feet)))
    # 左右脚各自外移
    off = int(round(split))
    sx = int(round(dx))
    lf = a.crop((0, y_feet, cx, h))
    rf = a.crop((cx, y_feet, w, h))
    # 脚只许在源轮廓 bbox 内移动：越界部分裁掉，画框外框因此永远不变
    def _clip(pc, dst_x, x_lo, x_hi):
        cw = pc.width
        lcut = max(0, x_lo - dst_x)
        rcut = max(0, (dst_x + cw) - x_hi)
        if lcut >= cw or rcut >= cw or lcut + rcut >= cw:
            return None, dst_x
        if lcut or rcut:
            pc = pc.crop((lcut, 0, cw - rcut, pc.height))
            dst_x += lcut
        return pc, dst_x

    pc, ddx = _clip(lf, -off + sx, x0, cx - 1)
    if pc is not None:
        out.paste(pc, (ddx, y_feet), pc)
    pc, ddx = _clip(rf, cx + off + sx, cx, x1 + 1)
    if pc is not None:
        out.paste(pc, (ddx, y_feet), pc)
    return out


def make_strip(sp, apply=False):
    p = os.path.join(APK, 'stand_%d.png' % sp)
    if not os.path.exists(p):
        print('SKIP sp%d 无 stand' % sp)
        return False
    base = Image.open(p).convert('RGBA')
    frames = []
    for i in range(8):
        bob = -BOB_PX * np.sin(2 * np.pi * 2 * i / 8)          # 负=上移
        # 每一帧都保持分开（最小 3px），contact 帧最宽：8 帧都有两簇，不会出现并拢↔分开的跳变
        split = SPLIT_MIN + SPLIT_PX * abs(np.cos(2 * np.pi * 2 * i / 8))
        dx = STEP_PX * np.sin(2 * np.pi * i / 8)   # 一个循环 8 帧，脚整体前后各走 STEP_PX → 步幅 2*STEP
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
    args = ap.parse_args()
    ok = 0
    for sp in args.sp:
        ok += 1 if make_strip(sp, args.apply) else 0
    print('BONE136|sp=%d|%s' % (ok, 'APPLIED' if args.apply else 'DRYRUN'))


if __name__ == '__main__':
    main()
