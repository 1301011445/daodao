# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-25 | 稻塚 16:9 基准图调色：地面暖色相 +10° 回拨到金黄，保住定色锚点与单一灯火焦点
"""稻塚 16:9 基准图定色脚本（场景轮 2026-12-25）

输入：image_edit 扩幅重渲 + 压暖高光 + 田埂加小马灯后的候选 2（2730×1536）。
处理：只对 y>=37% 的地面带、H 4°–29° 且 S>=25/255 的橙红像素，H 整体 +10°（HSV 0–255，
      用 Pillow 原生 HSV 通道避免浮点色相边界漂移），让稻田从偏红橙回到定色稿的金黄赭石；
      天空、远山、土塚背阴、马灯暖高亮一律不碰。
输出：GroundTruth 16:9 基准图（PNG，2730×1536）。

用法：
  python 稻塚_16x9调色.py [--src 候选.png] [--out 成品.png] [--shift 10]
"""
import os, sys, argparse
import numpy as np
from PIL import Image

ROOT = r'F:\Daodao'
DEFAULT_SRC = os.path.join(ROOT, r'形象\场景\稻塚_16x9_20261225\after\稻塚_16x9_候选2_油灯版.png')
DEFAULT_OUT = os.path.join(ROOT, r'形象\场景\稻塚_16x9_20261225\after\稻塚_16x9_基准_v1.png')

def grade(src, out, shift_deg=10.0, y_start=0.37, h_lo_deg=4.0, h_hi_deg=29.0, s_min=25):
    im = Image.open(src).convert('RGB')
    W, H = im.size
    hsv = np.asarray(im.convert('HSV')).copy()
    y0 = int(y_start * H)
    lo = int(round(h_lo_deg / 360.0 * 256.0))
    hi = int(round(h_hi_deg / 360.0 * 256.0))
    sh = int(round(shift_deg / 360.0 * 256.0))
    ha = hsv[..., 0].astype(np.int16)
    mask = np.zeros((H, W), dtype=bool)
    mask[y0:, :] = True
    mask &= (ha >= lo) & (ha < hi) & (hsv[..., 1] >= s_min)
    ha2 = ha.copy()
    ha2[mask] = (ha[mask] + sh) % 256
    hsv[..., 0] = ha2.astype(np.uint8)
    out_im = Image.fromarray(hsv, 'HSV').convert('RGB')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    out_im.save(out, optimize=True)
    print('DAOGROUND_GRADE|src=%s|out=%s|size=%dx%d|shift=%.1fdeg|band_y>=%.2f|hue=[%.1f,%.1f)deg|moved=%.1f%%' % (
        os.path.basename(src), os.path.basename(out), W, H, shift_deg, y_start, h_lo_deg, h_hi_deg,
        float(mask.mean()) * 100.0))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default=DEFAULT_SRC)
    ap.add_argument('--out', default=DEFAULT_OUT)
    ap.add_argument('--shift', type=float, default=10.0)
    a = ap.parse_args()
    grade(a.src, a.out, a.shift)
    return 0


if __name__ == '__main__':
    sys.exit(main())