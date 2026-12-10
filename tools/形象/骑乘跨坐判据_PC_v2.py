# -*- coding: utf-8 -*-
"""骑乘跨坐判据 PC v2（2026-12-10）
v1 的坐骨线用"首个断空"定位，被长裙/长发打断，量出来的 0.894 离谱（只框到一只脚）。
v2 改成固定解剖带：以包围盒高度为基准，臀线取 0.62、鞋底取 0.97，
腿区 = y∈[0.62,0.97]。四条：
  R1 重心偏：腿区质量重心 x 相对包围盒中线 ≤2.5%
  R2 双腿分侧：中线左右各 ≥10% 像素
  R3 双脚外扩：左右延展各 ≥0.10×包围盒宽
  R4 鞋底同高：左右两只脚的最低点 y 差 ≤6% 包围盒高（跨坐两脚大体齐平，侧坐常一高一低）
最后出对照图：每张画臀线与中线，腿区染红。
"""
import os
from PIL import Image, ImageDraw
import numpy as np

RD = r'F:\Daodao\形象\骑姿'
OUT = r'F:\Daodao\_ride_straddle_audit.png'
BAND_HIP, BAND_SOLE = 0.62, 0.97

NAMES = ['橘猫少年', '白兔少女', '狐狸少女', '熊猫少女', '恐龙少女', '企鹅少年', '蓝发少女',
         '黑发少年', '银发剑客', '魔法师少女', '古风少女', '机械少年', '白衫少年', '青衫少女']


def mm(im):
    a = np.array(im.convert('RGBA'))
    vis = a[..., 3] > 40
    ys, xs = np.where(vis)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    bw, bh = x1 - x0, y1 - y0
    midx = (x0 + x1) / 2.0
    yy0, yy1 = int(y0 + bh * BAND_HIP), int(y0 + bh * BAND_SOLE)
    reg = vis[yy0:yy1, :]
    ys2, xs2 = np.where(reg)
    if len(xs2) == 0:
        return None
    n = len(xs2)
    lr = (xs2 < midx).sum() / n
    rr = (xs2 >= midx).sum() / n
    lext = (midx - xs2.min()) / bw
    rext = (xs2.max() - midx) / bw
    cx = (xs2.mean() - midx) / bw * 100
    # 两脚最低点：腿区左右半最低的可见 y（相对包围盒）
    lowl = (ys2[xs2 < midx].max() if (xs2 < midx).any() else -1)
    lowr = (ys2[xs2 >= midx].max() if (xs2 >= midx).any() else -1)
    dl = (yy0 + lowl - y0) / bh * 100 if lowl >= 0 else -1
    dr = (yy0 + lowr - y0) / bh * 100 if lowr >= 0 else -1
    return dict(bw=bw, bh=bh, x0=x0, x1=x1, y0=y0, y1=y1, midx=midx, yy0=yy0, yy1=yy1,
                lr=lr, rr=rr, lext=lext, rext=rext, cx=cx, dl=dl, dr=dr, reg=reg)


def judge(tag, im):
    m = mm(im)
    if m is None:
        return None, None, ('空',)
    r1 = abs(m['cx']) <= 2.5
    r2 = m['lr'] >= 0.10 and m['rr'] >= 0.10
    r3 = m['lext'] >= 0.10 and m['rext'] >= 0.10
    r4 = abs(m['dl'] - m['dr']) <= 6
    ok = r1 and r2 and r3 and r4
    print('%-14s 重心%+5.1f%%  左/右 %3.0f%%/%3.0f%%  外扩 %.2f/%.2f  脚底 %.0f%%/%.0f%%  -> %s %s %s %s  %s' % (
        tag, m['cx'], m['lr'] * 100, m['rr'] * 100, m['lext'], m['rext'], m['dl'], m['dr'],
        'OK' if r1 else 'FAIL', 'OK' if r2 else 'FAIL', 'OK' if r3 else 'FAIL', 'OK' if r4 else 'FAIL',
        'PASS' if ok else 'FAIL'))
    return ok, m, (r1, r2, r3, r4)


rows = []
for k, nm in enumerate(NAMES):
    p = os.path.join(RD, '骑姿_%d_原.png' % k)
    if not os.path.exists(p):
        continue
    im = Image.open(p)
    ok, m, s = judge('%d %s' % (k, nm), im)
    rows.append((('%d %s' % (k, nm), im, ok, m, s)))

print('\n合计 PASS %d/%d' % (sum(1 for r in rows if r[2]), len(rows)))

# 对照图：14 张并排（每张缩到 220 高），画臀线/中线，腿区染红
th = 240
cols = 5
cellw = 200
sheet = Image.new('RGB', (cellw * cols, (th + 18) * ((len(rows) + cols - 1) // cols)), (30, 32, 36))
d = ImageDraw.Draw(sheet)
for i, (tag, im, ok, m, s) in enumerate(rows):
    w = int(im.width * th / im.height)
    sc = im.convert('RGBA').resize((w, th), Image.LANCZOS)
    base = Image.new('RGBA', (w, th), (30, 32, 36, 255))
    # 腿区染红
    ov = Image.new('RGBA', sc.size, (0, 0, 0, 0))
    ao = np.array(ov)
    a = np.array(sc)
    sy0, sy1 = int(m['yy0'] * th / m['bh'] * m['bh'] / im.height * 1.0) if False else 0, 0
    yy0 = int(m['yy0'] / im.height * th)
    yy1 = int(m['yy1'] / im.height * th)
    mask = (a[yy0:yy1, :, 3] > 40)
    ao[yy0:yy1, :, 0][mask] = 255
    ao[yy0:yy1, :, 1][mask] = 60
    ao[yy0:yy1, :, 3][mask] = 90
    ov = Image.fromarray(ao, 'RGBA')
    base.alpha_composite(sc)
    base.alpha_composite(ov)
    dd = ImageDraw.Draw(base)
    midd = int(m['midx'] / im.width * w)
    dd.line([(midd, 0), (midd, th)], fill=(255, 90, 90, 255))
    dd.line([(0, yy0), (w, yy0)], fill=(255, 210, 80, 255))
    px = (i % cols) * cellw
    py = (i // cols) * (th + 18)
    sheet.paste(base.convert('RGB'), (px, py + 16))
    d.text((px + 4, py + 2), '%s %s' % (tag, 'OK' if ok else 'FAIL'),
           fill=(120, 230, 150) if ok else (255, 120, 120))
sheet.save(OUT)
print('对照图', OUT)
