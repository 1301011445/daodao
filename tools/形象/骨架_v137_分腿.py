# -*- coding: utf-8 -*-
"""骨架 v137 分腿走路：在 v136 的「髋线上下两段」基础上补三件事，专门治
底部分段不干净的形象（10/11/13 号：裙摆宽、道具小岛混进脚簇）。

v136 真跑问题（2026-12-15）：
  sp11 底部有个 6px 宽的道具小岛（x=42..47），分腿后每帧 4 簇，脚横跳 8.7%；
  sp13 裙摆宽 184px 把两只脚连成一片，分腿不到位，分开 0 帧、脚横跳 21%；
  sp10 底部分不开，分开 0 帧。

v137 三条改动（都按骨架几何来，不靠手调）：
  R1 道具小岛清理：底带里宽度 ≤8px、且离主体最近段 ≥6px 的孤立段，判定为道具，
     全帧清掉（只清底带以下 12 行，不动上身）。
  R2 中线强制分缝：分腿量 ≥2px 的帧，在身体中线正负 1px 上清一条透明竖缝，
     保证「两脚分开」是集簇意义上的真分开，不是靠像素模糊。
  R3 逐形象参数：--split-min/--split/--step 可调，脚本自带 sweep，
     在「每帧簇数 ∈{1,2}」前提下取最大分腿量。

判据对齐 tools\\形象\\骨架连续判据.py C1–C4。
用法：
  python -X utf8 骨架_v137_分腿.py --sp 11 13 --apply
  python -X utf8 骨架_v137_分腿.py --sp 13 --apply --split-min 3 --split 6
"""
import argparse
import importlib.util
import os
import shutil

import numpy as np
from PIL import Image

APK = r'F:\Daodao\src\_apk\assets'
W, H = 192, 384
BOB_PX = 3.6
REF_Y_START = 0.60      # 髋线（围盒高比例），与 v136 一致
REF_ANKLE = 0.84
ISLAND_W = 8            # R1：≤8px 宽视为碎岛
ISLAND_GAP = 6          # R1：与主体间隔 ≥6px 才清


def _segments(mask, minw=2):
    segs, s = [], None
    for x in range(len(mask)):
        if mask[x] and s is None:
            s = x
        elif not mask[x] and s is not None:
            if x - s >= minw:
                segs.append((s, x - 1))
            s = None
    if s is not None:
        segs.append((s, len(mask) - 1))
    return segs


def clean_islands(arr, y_from):
    """R1：底带碎岛清理"""
    al = arr[..., 3]
    band = al[y_from:, :] > 40
    mask = band.any(axis=0)
    segs = _segments(mask)
    if len(segs) < 2:
        return arr, 0
    keep = max(segs, key=lambda s: s[1] - s[0])
    killed = 0
    for s0, s1 in segs:
        if (s0, s1) == keep:
            continue
        w = s1 - s0 + 1
        gap = min(abs(s0 - keep[1]), abs(keep[0] - s1))
        if w <= ISLAND_W and gap >= ISLAND_GAP:
            arr[y_from:, s0:s1 + 1] = 0
            killed += 1
    return arr, killed


def force_center_gap(arr, cx, y_from, half=1):
    """R2：中线清缝，保证底带分成左右两簇"""
    arr[y_from:, max(0, cx - half):cx + half + 1] = 0
    return arr


def warp(base, bob, split, dx):
    a = np.array(base.convert('RGBA'))
    h, w = a.shape[:2]
    al = a[..., 3]
    ys, xs = np.where(al > 40)
    if len(ys) == 0:
        return base
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    body_h = y1 - y0 + 1
    y_start = int(round(y0 + body_h * REF_Y_START))
    fy, fx = np.where(al > 20)
    sel = fy >= int(round(y0 + body_h * REF_ANKLE))
    cx = int(round((fx[sel].min() + fx[sel].max()) / 2.0)) if sel.any() else int(round((x0 + x1) / 2.0))

    dy = int(round(bob))
    out = np.zeros_like(a)
    for y in range(0, y_start):
        sy = y - dy
        if 0 <= sy < h:
            out[y] = a[sy]
    off = float(split)
    sx = int(round(dx))
    for y in range(y_start, h):
        t = (y - y_start) / float(max(1, h - 1 - y_start))
        sh = int(round(off * t))
        row = a[y]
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

    out, _ = clean_islands(out, max(0, y1 - 12))
    if sh_total_ok(off):
        pass
    return Image.fromarray(out), cx, y1, off


def sh_total_ok(off):
    return off >= 2.0


def frame(base, bob, split, dx, cx=None):
    img, c, y1, off = warp(base, bob, split, dx)
    if off >= 2.0:
        a = np.array(img)
        a = force_center_gap(a, c, max(0, y1 - 4))
        img = Image.fromarray(a)
    return img


def cluster_count(img):
    a = np.array(img.convert('RGBA'))
    al = a[..., 3]
    ys = np.where(al > 40)[0]
    if len(ys) == 0:
        return 0
    bot = ys.max()
    band = al[max(0, bot - 6):bot + 1, :] > 40
    return len(_segments(band.any(axis=0)))


def sweep(sp):
    base = Image.open(os.path.join(APK, 'stand_%d.png' % sp)).convert('RGBA')
    for smin in (2.0, 2.5, 3.0, 3.5, 4.0, 5.0):
        for spx in (0.0, 2.0, 4.0, 6.0, 8.0):
            ok, n2 = True, 0
            for i in range(8):
                bob = -BOB_PX * np.sin(2 * np.pi * 2 * i / 8)
                split = smin + spx * abs(np.cos(2 * np.pi * 2 * i / 8))
                fr = frame(base, bob, split, 1.0).resize((W, H), Image.LANCZOS)
                c = cluster_count(fr)
                if c not in (1, 2):
                    ok = False
                    break
                n2 += 1 if c == 2 else 0
            if ok and n2 >= 2:
                return smin, spx
    return None


def make(sp, apply=False, smin=None, spx=None, step=1.0):
    base = Image.open(os.path.join(APK, 'stand_%d.png' % sp)).convert('RGBA')
    if smin is None or spx is None:
        got = sweep(sp)
        if not got:
            print('SWEEP_FAIL sp%d 无可用分腿量' % sp)
            return False
        smin, spx = got
    strip = Image.new('RGBA', (W * 8, H), (0, 0, 0, 0))
    for i in range(8):
        bob = -BOB_PX * np.sin(2 * np.pi * 2 * i / 8)
        split = smin + spx * abs(np.cos(2 * np.pi * 2 * i / 8))
        dx = step * np.sin(2 * np.pi * i / 8)
        strip.paste(frame(base, bob, split, dx).resize((W, H), Image.LANCZOS), (i * W, 0))
    out = os.path.join(APK, 'walk8_%d.png' % sp)
    if apply:
        bak = out + '.bak_20261215_bone137'
        if os.path.exists(out) and not os.path.exists(bak):
            shutil.copy2(out, bak)
        strip.save(out)
        print('WROTE sp%d %s split=%.1f+%.1f' % (sp, out, smin, spx))
    else:
        probe = os.path.join(APK, '_bone137_probe_%d.png' % sp)
        strip.save(probe)
        print('DRYRUN sp%d split=%.1f+%.1f' % (sp, smin, spx))
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sp', nargs='+', type=int, required=True)
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--split-min', type=float, default=None)
    ap.add_argument('--split', type=float, default=None)
    ap.add_argument('--step', type=float, default=1.0)
    args = ap.parse_args()
    ok = 0
    for sp in args.sp:
        ok += 1 if make(sp, args.apply, args.split_min, args.split, args.step) else 0
    print('BONE137|sp=%d|%s' % (ok, 'APPLIED' if args.apply else 'DRYRUN'))


if __name__ == '__main__':
    main()
