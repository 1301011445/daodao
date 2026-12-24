# -*- coding: utf-8 -*-
"""头号玩家美学判据 v1.0 | 2026-12-24 | 改了什么：新建，按《头号玩家》双层色彩制度给场景定色稿打分
用法：python 头号玩家美学判据.py --layer oasis <图.png> [更多图...]
      python 头号玩家美学判据.py --layer real  <图.png> [更多图...]
口径：创作学习/拉片_头号玩家_审美与构造.md
  oasis（绿洲/副本层）：高饱和、霓虹青/品红/暖橙三族各占一片、亮部要爆
  real （现世层）：低饱和、近灰蓝、高光压低、暗部成片
指标都在 HSV 上算；色相占比只统计 S>0.15 且 V>0.10 的像素（近灰像素不算色）。
"""
import os, sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def stats(path, maxside=480):
    im = Image.open(path).convert('RGB')
    im.thumbnail((maxside, maxside))
    a = np.asarray(im).astype(np.float32) / 255.0
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx, mn = a.max(2), a.min(2)
    v = mx
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    d = mx - mn + 1e-6
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    colored = (s > 0.15) & (v > 0.10)
    return {
        'meanS': float(s.mean()),
        'vivid': float(((s >= 0.40) & (v >= 0.35)).mean()),
        'cyan': float(((h >= 150) & (h < 200) & colored).mean()),
        'magenta': float(((h >= 280) & (h < 330) & colored).mean()),
        'warm': float((((h < 45) | (h >= 340)) & colored).mean()),
        'p95V': float(np.percentile(v, 95)),
        'p5V': float(np.percentile(v, 5)),
        'dark': float((v < 0.25).mean()),
    }


OASIS = [
    ('R1', '平均饱和度 meanS ≥ 0.40', lambda m: m['meanS'] >= 0.40, lambda m: '%.3f' % m['meanS']),
    ('R2', '高饱和像素 S≥.40&V≥.35 ≥ 0.25', lambda m: m['vivid'] >= 0.25, lambda m: '%.3f' % m['vivid']),
    ('R3', '霓虹青 150–200° ≥ 0.05', lambda m: m['cyan'] >= 0.05, lambda m: '%.3f' % m['cyan']),
    ('R4', '霓虹品红 280–330° ≥ 0.05', lambda m: m['magenta'] >= 0.05, lambda m: '%.3f' % m['magenta']),
    ('R5', '暖橙 0–45°/340°+ ≥ 0.05', lambda m: m['warm'] >= 0.05, lambda m: '%.3f' % m['warm']),
    ('R6', '亮部 p95V ≥ 0.75', lambda m: m['p95V'] >= 0.75, lambda m: '%.2f' % m['p95V']),
]
REAL = [
    ('R1', '平均饱和度 meanS ≤ 0.30', lambda m: m['meanS'] <= 0.30, lambda m: '%.3f' % m['meanS']),
    ('R2', '高饱和像素 ≤ 0.08', lambda m: m['vivid'] <= 0.08, lambda m: '%.3f' % m['vivid']),
    ('R3', '霓虹青+品红 ≤ 0.12（现实层不许霓虹成片）', lambda m: m['cyan'] + m['magenta'] <= 0.12, lambda m: '%.3f' % (m['cyan'] + m['magenta'])),
    ('R4', '暖色 ≤ 0.20（只留一抹余温）', lambda m: m['warm'] <= 0.20, lambda m: '%.3f' % m['warm']),
    ('R5', '亮部 p95V ≤ 0.65（高光压低）', lambda m: m['p95V'] <= 0.65, lambda m: '%.2f' % m['p95V']),
    ('R6', '暗部 V<0.25 占比 ≥ 0.35（阴沉成片）', lambda m: m['dark'] >= 0.35, lambda m: '%.3f' % m['dark']),
]


def run(layer, path):
    rules = OASIS if layer == 'oasis' else REAL
    m = stats(path)
    n_pass = 0
    for code, desc, fn, fmt in rules:
        ok = fn(m)
        n_pass += ok
        print('%s %s %s（实测 %s）' % ('PASS' if ok else 'FAIL', code, desc, fmt(m)))
    allok = n_pass == len(rules)
    print('RPOLOOK|layer=%s|file=%s|checks=%d|pass=%d|fail=%d|%s' % (
        layer, os.path.basename(path), len(rules), n_pass, len(rules) - n_pass, 'PASS' if allok else 'FAIL'))
    print('RPOLOOK_METRICS|meanS=%.3f|vivid=%.3f|cyan=%.3f|magenta=%.3f|warm=%.3f|p95V=%.2f|p5V=%.2f|dark=%.3f' % (
        m['meanS'], m['vivid'], m['cyan'], m['magenta'], m['warm'], m['p95V'], m['p5V'], m['dark']))
    return allok


if __name__ == '__main__':
    args = sys.argv[1:]
    if '--layer' not in args or len(args) < 3:
        print('RPOLOOK|usage: --layer oasis|real <img...>|FAIL'); sys.exit(1)
    i = args.index('--layer')
    layer = args[i + 1]
    if layer not in ('oasis', 'real'):
        print('RPOLOOK|bad layer|FAIL'); sys.exit(1)
    files = [a for j, a in enumerate(args) if j not in (i, i + 1)]
    ok = all([run(layer, p) for p in files])
    sys.exit(0 if ok else 1)