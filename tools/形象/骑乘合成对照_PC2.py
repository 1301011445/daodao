# -*- coding: utf-8 -*-
"""骑乘合成对照 PC v2（2026-12-10）
按 pet.cs 现行常量离线复算"人+坐骑"两种画法，量"腿压在坐骑身上"的像素：
  A 现行：非兽形坐骑 cutFrac=1（整幅骑姿叠上去，腿全压在坐骑上）
  B 建议：非兽形坐骑也裁到腰线 0.50（大腿封在腰下，腿交给坐骑身子挡）
常量：mh2=0.86*tH、rTop=saddle-rh*seat+rh*0.05、rh=0.86*mh2（pet.cs:9640-9678）
"""
import os
from PIL import Image, ImageDraw
import numpy as np

AD = r'F:\Daodao\src\_apk\assets'
OUT = r'F:\Daodao\_ride_compose_compare.png'
MOUNT_SEAT = [0.30, 0.13, 0.33, 0.28, 0.34, 0.40]
MOUNT_DX = [0.00, 0.00, 0.12, 0.03, 0.20, 0.05]
MOUNT_FILE = ['mount_unicorn.png', 'mount_cloud.png', 'mount_horse.png',
              'mount_sword.png', 'mount_deer.png', 'mount_crane.png']
RIDE_SEAT = [0.606, 0.668, 0.680, 0.665, 0.680, 0.652, 0.680, 0.579, 0.600, 0.667, 0.612, 0.609, 0.597, 0.883]
W, H = 640, 450
BG = (32, 34, 38, 255)


def alpha_mask(im, W, H, xy):
    c = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    c.alpha_composite(im, xy)
    return np.array(c)[..., 3] > 40, c


def compose(sp, mnt, cut):
    mp = os.path.join(AD, MOUNT_FILE[mnt])
    rp = os.path.join(AD, 'ride_%d.png' % sp)
    if not (os.path.exists(mp) and os.path.exists(rp)):
        return None, -1
    mount = Image.open(mp).convert('RGBA')
    rider = Image.open(rp).convert('RGBA')
    mh = H * 0.86
    mTop = -mh * 0.94
    mw = mh * mount.width / mount.height
    md = mh * (mount.width / mount.height) * MOUNT_DX[mnt]
    saddle = mTop + mh * MOUNT_SEAT[mnt]
    rh = mh * 0.86
    rw = rh * rider.width / rider.height
    rTop = saddle - rh * RIDE_SEAT[sp] + rh * 0.05

    mimg = mount.resize((int(mw), int(mh)), Image.LANCZOS)
    ab = mimg.split()[3].point(lambda v: 255 if v > 8 else 0).getbbox()
    mx = int(W / 2 - mw / 2 + md)
    myb = int(H * 0.96)
    mxy = (mx - ab[0], myb - (ab[3] - ab[1]))
    mmask, mcan = alpha_mask(mimg, W, H, mxy)

    rimg = rider.resize((int(rw), int(rh)), Image.LANCZOS)
    frac = 1.0 if not cut else 0.50
    rimg2 = rimg.crop((0, 0, rimg.width, int(rimg.height * frac)))
    # pet.cs 的锚点 A：坐骑底边在 A_y+0.06*mh（整只 TranslateTransform(cx, cy+66) 后的坐标）
    A_y = myb - 0.06 * mh
    rxy = (int(W / 2 - rw / 2 + md), int(A_y + rTop))
    rmask, rcan = alpha_mask(rimg2, W, H, rxy)

    base = Image.new('RGBA', (W, H), BG)
    base.alpha_composite(mcan)
    base.alpha_composite(rcan)
    return base, int((rmask & mmask).sum())


rows = []
for mnt, mname in ((1, '祥云'), (3, '飞剑'), (0, '独角兽')):
    for sp, sname in ((10, '阿青'), (8, '剑客')):
        for cut in (False, True):
            im, ov = compose(sp, mnt, cut)
            if im is None:
                print('缺素材', mname, sname, ov)
                continue
            tag = '%s+%s %s' % (mname, sname, 'B裁腰' if cut else 'A现行')
            print('%-18s 腿压坐骑像素=%6d' % (tag, ov))
            rows.append((tag, im, ov))

if rows:
    cols = 3
    rn = (len(rows) + cols - 1) // cols
    sheet = Image.new('RGB', (W * cols, H * rn), (30, 32, 36))
    d = ImageDraw.Draw(sheet)
    for i, (tag, im, ov) in enumerate(rows):
        px, py = (i % cols) * W, (i // cols) * H
        sheet.paste(im.convert('RGB'), (px, py))
        d.text((px + 6, py + 4), '%s  压%d像素' % (tag, ov), fill=(255, 230, 120))
    sheet.resize((sheet.width * 2 // 3, sheet.height * 2 // 3), Image.LANCZOS).save(OUT)
    print('对照图', OUT)
