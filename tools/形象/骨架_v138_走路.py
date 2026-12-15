# -*- coding: utf-8 -*-
"""骨架 v138 走路：把「分腿量」与「脚的前后位移」解耦。

v136 的毛病：split 与 dx 都按 sin/cos 在同几帧起伏，两者互相抵消，
脚簇中心几乎不动（实测 sp9 step18 时单脚位移只剩 1px）。
v138 改成：split 固定（保证每帧两簇），只有 dx 走正弦，
脚整体前后各走 STEP_PX，单脚位移≈2*STEP_PX，稳定可测。

用法：
  python -X utf8 骨架_v138_走路.py --sp 9 10 --apply --split 6 --step 8 --bob 2.4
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


v136 = _load(r'F:\Daodao\tools\形象\骨架_v136_走路.py', 'v136')
judge = _load(r'F:\Daodao\tools\形象\走路步幅判据.py', 'wj')


def strip(sp, bob, split, step):
    p = os.path.join(APK, 'stand_%d.png' % sp)
    base = Image.open(p).convert('RGBA')
    frames = []
    for i in range(8):
        bobY = -bob * np.sin(2 * np.pi * 2 * i / 8)
        dx = step * np.sin(2 * np.pi * i / 8)
        frames.append(v136.warp_frame(base, bobY, split, dx))
    s = Image.new('RGBA', (W * 8, H), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        s.paste(f.resize((W, H), Image.LANCZOS), (i * W, 0))
    return s


def score(st):
    tmp = os.path.join(APK, '_v138_tmp.png')
    st.save(tmp)
    m = judge.measure(tmp)
    w1 = 100.0 * m['band_range'] / m['h']
    w2 = 100.0 * m['cx_range'] / m['h']
    w4 = 100.0 * m['foot_shift'] / m['h']
    w5 = 100.0 * sum(1 for c in m['n_clusters'] if c >= 2) / max(1, len(m['n_clusters']))
    wide = m['band_lo'] >= 0.22 * m['w']
    ok = (w1 >= 8.0 or (wide and w5 >= 50.0)) and (max(w2, w4) >= 3.5) and (m['head_drift'] <= 0.02 * m['h'])
    return ok, (w1, w2, w4, w5, m['head_drift'])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sp', nargs='+', type=int, required=True)
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--bob', type=float, default=2.4)
    ap.add_argument('--step', type=float, default=None)
    ap.add_argument('--split', type=float, default=None)
    args = ap.parse_args()
    okn = 0
    for sp in args.sp:
        best = None
        steps = [args.step] if args.step else [5, 6, 7, 8, 10, 12]
        for split in ([10] if args.split else [3, 4, 5, 6, 8]):
            for st in steps:
                img = strip(sp, args.bob, split, st)
                ok, nums = score(img)
                if best is None or (nums[2], nums[0]) > (best[1][2], best[1][0]):
                    best = (ok, nums, img, split, st)
                if ok:
                    best = (ok, nums, img, split, st)
                    break
            if best[0]:
                break
        ok, nums, img, split, st = best
        print('%s sp%-2d W1 %.1f%% W2 %.1f%% W4 %.1f%% 双簇 %.0f%% 头漂 %dpx split=%s step=%s'
              % ('PASS' if ok else 'FAIL', sp, nums[0], nums[1], nums[2], nums[3], nums[4], split, st))
        if ok and args.apply:
            out = os.path.join(APK, 'walk8_%d.png' % sp)
            bak = out + '.bak_20261215_bone138'
            if os.path.exists(out) and not os.path.exists(bak):
                shutil.copy2(out, bak)
            img.save(out)
            okn += 1
            print('  WROTE sp%d' % sp)
    print('BONE138|sp=%d|ok=%d|%s' % (len(args.sp), okn, 'APPLIED' if args.apply else 'DRYRUN'))


if __name__ == '__main__':
    main()

