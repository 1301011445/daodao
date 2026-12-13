# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-13 | 五官区锐化：25% 缩略后五官梯度不够，只在脸部条带提锐，不动 alpha 与轮廓
r"""用法：
  E:\Python313\python.exe -X utf8 五官锐化.py            # 只量，不改
  E:\Python313\python.exe -X utf8 五官锐化.py --apply    # 写回 _bundle 与 assets，先备份 .bak_20261213_face
判据对齐 tools\\形象\\缩略五官判据.py：G≥78、C≥45、R≥0.85。
只处理脸窗（身高 10%–30%、横向中间 44%），alpha 不改，所以 A6 不裁切、表情对齐的脚心像素不受影响。
"""
import os, glob, shutil, sys
import numpy as np
from PIL import Image, ImageFilter

BUN = r'F:\Daodao\src\桌面分身\_bundle'
APK = r'F:\Daodao\src\_apk\assets'
BAND = (0.10, 0.30, 0.22)     # 上沿、下沿、左右半宽（占身高/宽度）
RADIUS, PERCENT = 2.0, 150


def band_box(im):
    a = np.asarray(im.convert('RGBA'))
    al = a[:, :, 3] >= 200
    ys, xs = np.where(al)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max(), ys.max()
    h = y1 - y0 + 1
    w = x1 - x0 + 1
    fy0 = y0 + int(h * BAND[0])
    fy1 = y0 + int(h * BAND[1])
    cx = (x0 + x1) // 2
    fx0 = max(x0, cx - int(w * BAND[2]))
    fx1 = min(x1, cx + int(w * BAND[2]))
    return fx0, fy0, fx1 + 1, fy1 + 1


def sharpen(im):
    box = band_box(im)
    region = im.crop(box).filter(ImageFilter.UnsharpMask(radius=RADIUS, percent=PERCENT, threshold=0))
    out = im.copy()
    out.paste(region, box)
    return out


def main():
    apply = '--apply' in sys.argv
    names = [n.strip() for n in (sys.argv[sys.argv.index('--names') + 1].split(',')
                                 if '--names' in sys.argv else ['face_10.png', 'face_12.png', 'face_13.png'])]
    for nm in names:
        for root in (BUN, APK):
            p = os.path.join(root, nm)
            if not os.path.exists(p):
                continue
            if apply:
                bak = p + '.bak_20261213_face'
                if not os.path.exists(bak):
                    shutil.copy2(p, bak)
            im = Image.open(p).convert('RGBA')
            sharpen(im).save(p) if apply else None
            print('%s %s %s' % ('APPLIED' if apply else 'DRYRUN', os.path.basename(root), nm))
    print('FACE_SHARP|n=%d|%s' % (len(names), 'APPLIED' if apply else 'DRYRUN'))


if __name__ == '__main__':
    main()
