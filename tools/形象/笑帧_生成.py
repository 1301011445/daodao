# -*- coding: utf-8 -*-
"""笑帧生成（2026-12-04）——把「张嘴笑」三帧贴回形象立绘，产出可播放的 4 帧笑。

做法与剑客表情同源：从立绘（此刻已是 happy 那张）裁出头部区域交给模型只改五官，
回来缩回原尺寸、按立绘原坐标贴回；椭圆外一个像素不动，所以剪影、站位、佩剑角度全不变。

产出三处：
  src/桌面分身/_bundle/expr_{sp}_laugh{2,3,4}.png   （重打包用）
  src/桌面分身/_expr/laugh{2,3,4}_{sp}.png          （桌面运行时优先读这里）
  F:/Daodao/_expr/laugh{2,3,4}_{sp}.png             （运行目录，重启即生效）

用法：python 笑帧_生成.py --sp 8 --in "gen1.png,gen2.png,gen3.png"
"""
import argparse, json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

ROOT = r'F:\Daodao'
BUN = os.path.join(ROOT, r'src\桌面分身\_bundle')
SRC = os.path.join(ROOT, r'src\桌面分身\_expr')
RUN = os.path.join(ROOT, '_expr')
BOXJ = os.path.join(ROOT, r'形象\_laugh_src.json')


def near_white_guard(patch, th=244):
    """生成图的白底不许糊进发丝：原 alpha 乘一张「非近白」掩膜，就地改，不换图。"""
    arr = np.asarray(patch.convert('RGB')).astype(np.int16)
    keep = (arr.min(axis=2) < th)
    a = np.where(keep, 255, 0).astype(np.uint8)
    patch.putalpha(ImageChops.multiply(patch.getchannel('A'), Image.fromarray(a, 'L')))
    return patch


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sp', type=int, required=True)
    ap.add_argument('--in', dest='ins', required=True, help='逗号分隔的三张生成图，依次为 laugh2/3/4')
    a = ap.parse_args()

    boxes = json.load(open(BOXJ, encoding='utf-8'))
    bx = boxes[str(a.sp)]
    L, T, R, B = bx['L'], bx['T'], bx['R'], bx['B']
    hw, top, cx = bx['hw'], bx['top'], bx['cx']

    base = Image.open(os.path.join(BUN, 'expr_%d_happy.png' % a.sp)).convert('RGBA')
    W, H = base.size
    e = int(min(hw * 0.50, W * 0.26))          # 椭圆半径：头宽一半，但不许超过画布 26%（防大帽子算出天宽）
    cy = top + int(hw * 0.52)
    if cy + e > H: cy = H - e - 1

    outs = []
    for i, path in enumerate(a.ins.split(',')):
        n = i + 2
        g = Image.open(path.strip()).convert('RGB').resize((R - L, B - T), Image.LANCZOS)
        patch = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        patch.paste(g, (L, T))
        patch = near_white_guard(patch)
        m = Image.new('L', (W, H), 0)
        ImageDraw.Draw(m).ellipse((cx - e, cy - e, cx + e, cy + e), fill=255)
        m = m.filter(ImageFilter.GaussianBlur(5))
        patch.putalpha(ImageChops.multiply(patch.getchannel('A'), m))
        out = Image.alpha_composite(base, patch)

        for d, nm in ((BUN, 'expr_%d_laugh%d.png' % (a.sp, n)),
                      (SRC, 'laugh%d_%d.png' % (n, a.sp)),
                      (RUN, 'laugh%d_%d.png' % (n, a.sp))):
            out.save(os.path.join(d, nm))
        outs.append(out)
        print('LAUGH|sp=%d|n=%d|%dx%d|椭圆 cx=%.0f cy=%d e=%d' % (a.sp, n, W, H, cx, cy, e))

    # 四帧拼条：happy + laugh2/3/4，只看头部
    Hh = 300
    ims = [base] + outs
    s = Image.new('RGBA', (sum(int(i.width * Hh / i.height) for i in ims) + 8 * (len(ims) + 1), Hh + 16), (236, 239, 243, 255))
    x = 8
    for im in ims:
        c = im.resize((int(im.width * Hh / im.height), Hh), Image.LANCZOS)
        s.alpha_composite(c, (x, 8))
        x += c.width + 8
    os.makedirs(os.path.join(ROOT, '形象'), exist_ok=True)
    s.convert('RGB').save(os.path.join(ROOT, '形象', '_laugh_%d_1204.png' % a.sp))
    print('STRIP|sp=%d|%s' % (a.sp, os.path.join(ROOT, '形象', '_laugh_%d_1204.png' % a.sp)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
