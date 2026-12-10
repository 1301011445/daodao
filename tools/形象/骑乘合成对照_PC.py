# -*- coding: utf-8 -*-
"""骑乘合成对照 PC v1（2026-12-10）
按 pet.cs 现行常量离线复算"人+坐骑"的两种画法，量"腿压在坐骑身上"的像素面积：
  A 现行：非兽形坐骑 cutFrac=1（整幅骑姿叠在坐骑上，腿全部压在坐骑身上）
  B 建议：非兽形坐骑也裁到腰线 waistR+0.03（腿交给坐骑身子挡）
常量来源 pet.cs:9640-9678（mh2=0.86、rTop=saddle-rh*RIDE_SEAT+rh*0.05）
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


def load(p):
    if not os.path.exists(p):
        return None
    return Image.open(p).convert('RGBA')


def compose(sp, mnt, cut):
    mount = load(os.path.join(AD, MOUNT_FILE[mnt]))
    rider = load(os.path.join(AD, 'ride_%d.png' % sp))
    if mount is None or rider is None:
        return None, None
    tH = H
    mh = tH * 0.86
    mTop = -mh * 0.94
    # 坐骑底边落在画布底附近（pet.cs 用 cy+66 作锚，这里按底边对齐近似）
    mw = mh * mount.width / mount.height
    md = mh * (mount.width / mount.height) * MOUNT_DX[mnt]
    saddle = mTop + mh * MOUNT_SEAT[mnt]
    rh = mh * 0.86
    rw = rh * rider.width / rider.height
    rTop = saddle - rh * RIDE_SEAT[sp] + rh * 0.05
    base = Image.new('RGBA', (W, H), (32, 34, 38, 255))
    # 坐骑：底边贴画布底 96%
    mx = int(W / 2 - mw / 2 + md)
    myb = int(H * 0.96)
    myt = myb - int(mh)
    base.alpha_composite(mount.resize((int(mw), int(mh)), Image.LANCZOS), (mx, myt)) if False else None
    # 精确位置：把图像的"画布锚点"当作 (W/2, H*0.96)
    mimg = mount.resize((int(mw), int(mh)), Image.LANCZOS)
    # 坐骑图自身底边对齐 myb（多数素材底部是留白，用 alpha bbox 底对齐更贴近）
    ab = mimg.split()[3].point(lambda v: 255 if v > 8 else 0).getbbox()
    base.alpha_composite(mimg, (mx - ab[0], myb - (ab[3] - ab[1]) - 0))
    # 人：锚点同上，原点在"脚底中心"附近，按 rTop 相对 saddle 放置
    rimg = rider.resize((int(rw), int(rh)), Image.LANCZOS)
    frac = 1.0 if cut else 0.50
    dh = int(rimg.height * frac)
    rimg2 = rimg.crop((0, 0, rimg.width, dh))
    rx = int(W / 2 - rw / 2)
    ry = myt + int(rTop)
    base.alpha_composite(rimg2, (rx, ry))
    # 归到"腿压在坐骑上"的面积
    ra = np.array(rimg2)[..., 3] > 40
    full = np.zeros((H, W), bool)
    full[ry:ry + dh, rx:rx + rimg2.width] |= ra
    ma = np.zeros((H, W), bool)
    mimg_full = np.zeros((H, W, 4), np.uint8)
    moff = (mx - ab[0], myb - (ab[3] - ab[1]))
    mmask = np.zeros((H, W), bool)
    mh2_, mw2_ = mimg.size
    y0, x0 = moff[1], moff[0]
    mmask[y0:y0 + mh2_, x0:x0 + mw2_] = (np.array(mimg)[..., 3] > 40)[:max(0, min(mh2_, H - y0)), :max(0, min(mw2_, W - x0))]
    overlap = int((full & mmask).sum())
    return base, overlap


rows = []
for mnt, mname in ((1, '祥云'), (3, '飞剑'), (0, '独角兽')):
    for sp, sname in ((10, '阿青'), (8, '剑客')):
        for cut in (False, True):
            im, ov = compose(sp, mnt, cut)
            if im is None:
                print('缺素材', mname, sname)
                continue
            tag = '%s+%s %s' % (mname, sname, 'B裁腰' if cut else 'A现行')
            print('%-16s 腿压坐骑像素=%6d' % (tag, ov))
            rows.append((tag, im, ov))

if rows:
    cell = (W, H)
    cols = 3
    rn = (len(rows) + cols - 1) // cols
    sheet = Image.new('RGB', (cell[0] * cols, cell[1] * rn), (30, 32, 36))
    d = ImageDraw.Draw(sheet)
    for i, (tag, im, ov) in enumerate(rows):
        px, py = (i % cols) * W, (i // cols) * H
        sheet.paste(im.convert('RGB'), (px, py))
        d.text((px + 6, py + 4), '%s  压%dk' % (tag, ov / 1000), fill=(255, 230, 120))
    sheet.resize((sheet.width * 2 // 3, sheet.height * 2 // 3), Image.LANCZOS).save(OUT)
    print('对照图', OUT)
