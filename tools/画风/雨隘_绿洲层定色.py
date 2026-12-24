# -*- coding: utf-8 -*-
"""雨隘 绿洲层定色 v1.0 | 2026-12-24 | 改了什么：新建，按《头号玩家》绿洲层色制把雨隘 16:9 基准图调成高饱和霓虹定色稿
用法：python 雨隘_绿洲层定色.py [输入png] [输出png]
口径：创作学习/拉片_头号玩家_审美与构造.md 第四节；验收 tools/画风/头号玩家美学判据.py --layer oasis
做法（确定性 HSV 调色，不碰构图）：
  1) 色相：冷区 160–252° 收进霓虹青 172–199°；252° 以上保留紫/品红；暖区不动
  2) 饱和度：全局 ×1.62+0.08；青色家族 ×2.05+0.18
  3) 明度：gamma 0.70 提亮再 ×1.14；暖色 ×1.16（灯笼金更亮）
"""
import os
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, '形象', '场景', '雨隘_16x9_20261220', 'after', '雨隘_16x9_基准_v1.png')
DST = os.path.join(ROOT, '形象', '场景', '雨隘_16x9_20261220', 'after', '雨隘_16x9_绿洲层定色稿_v2.png')


def main():
    src = os.path.abspath(__import__('sys').argv[1]) if len(__import__('sys').argv) > 1 else SRC
    dst = os.path.abspath(__import__('sys').argv[2]) if len(__import__('sys').argv) > 2 else DST
    a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32) / 255.0
    mx, mn = a.max(2), a.min(2)
    v = mx
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    d = mx - mn + 1e-6
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    h2 = h.copy()
    cool = (h >= 160) & (h < 252)
    h2[cool] = 172 + ((h[cool] - 160) / 92.0) * 27
    cy = (h2 >= 150) & (h2 < 200)
    s2 = np.clip(s * 1.62 + 0.08, 0, 1)
    s2 = np.where(cy, np.clip(s * 2.05 + 0.18, 0, 1), s2)
    v2 = np.clip(v, 0, 1) ** 0.70
    v2 = np.clip(v2 * 1.14, 0, 1)
    warm = (h2 < 45) | (h2 >= 340)
    v2 = np.where(warm, np.clip(v2 * 1.16, 0, 1), v2)
    c = v2 * s2
    x = c * (1 - np.abs((h2 / 60.0) % 2 - 1))
    m = v2 - c
    z = np.zeros_like(h2)
    i = np.floor(h2 / 60).astype(int) % 6
    rr = np.choose(i, [c, x, z, z, x, c])
    gg = np.choose(i, [x, c, c, x, z, z])
    bb = np.choose(i, [z, z, x, c, c, x])
    out = np.clip(np.stack([rr + m, gg + m, bb + m], -1), 0, 1)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save(dst)
    print('saved', dst, os.path.getsize(dst))


if __name__ == '__main__':
    main()