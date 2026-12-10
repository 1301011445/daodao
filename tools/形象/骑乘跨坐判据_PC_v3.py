# -*- coding: utf-8 -*-
"""骑乘跨坐判据 PC v3（2026-12-10）
v2 的 R1 用腿区"质量重心"，会被尾巴、披风、佩剑这些非腿像素带偏（橘猫少年 +3.6%、狐狸少女 +3.4%、
恐龙少女 +4.8%、机械少年 +5.5% 全是道具偏重心，不是腿的问题）。
v3 改成量"两脚"本身：
  R1 两脚对称：足区（y∈[0.88,0.99]）中线左右各取可见像素的 x 质心，
                左右到中线的距离差 ≤6%×包围盒宽
  R2 双腿分侧：腿区（y∈[0.62,0.97]）中线左右各 ≥10% 像素
  R3 双脚外扩：腿区左右延展各 ≥0.10×包围盒宽
  R4 鞋底同高：左右足区最低 y 差 ≤6%×包围盒高
"""
import os
from PIL import Image, ImageDraw
import numpy as np

RD = r'F:\Daodao\形象\骑姿'
OUT = r'F:\Daodao\_ride_straddle_audit3.png'
NAMES = ['橘猫少年', '白兔少女', '狐狸少女', '熊猫少女', '恐龙少女', '企鹅少年', '蓝发少女',
         '黑发少年', '银发剑客', '魔法师少女', '古风少女', '机械少年', '白衫少年', '青衫少女']


def mm(im):
    a = np.array(im.convert('RGBA'))
    vis = a[..., 3] > 40
    ys, xs = np.where(vis)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    bw, bh = x1 - x0, y1 - y0
    midx = (x0 + x1) / 2.0
    leg = vis[int(y0 + bh * 0.62):int(y0 + bh * 0.97), :]
    foot = vis[int(y0 + bh * 0.88):int(y0 + bh * 0.99), :]
    ly, lx = np.where(leg)
    fy, fx = np.where(foot)
    if len(lx) == 0 or len(fx) == 0:
        return None
    d = dict(bw=bw, bh=bh, midx=midx, y0=y0, x0=x0, x1=x1)
    d['lr'] = (lx < midx).sum() / len(lx)
    d['rr'] = 1 - d['lr']
    d['lext'] = (midx - lx.min()) / bw
    d['rext'] = (lx.max() - midx) / bw
    fl = fx[fx < midx]; fr = fx[fx >= midx]
    d['fxL'] = fl.mean() if len(fl) else midx
    d['fxR'] = fr.mean() if len(fr) else midx
    d['asym'] = abs((midx - d['fxL']) - (d['fxR'] - midx)) / bw * 100
    yy0 = int(y0 + bh * 0.88)
    d['dl'] = ((yy0 + fy[fx < midx].max()) - y0) / bh * 100 if len(fl) else -1
    d['dr'] = ((yy0 + fy[fx >= midx].max()) - y0) / bh * 100 if len(fr) else -1
    return d


def judge(tag, im):
    m = mm(im)
    if m is None:
        return None, None
    r1 = m['asym'] <= 6
    r2 = m['lr'] >= 0.10 and m['rr'] >= 0.10
    r3 = m['lext'] >= 0.10 and m['rext'] >= 0.10
    r4 = abs(m['dl'] - m['dr']) <= 6
    ok = all((r1, r2, r3, r4))
    print('%-14s 两脚不对称 %4.1f%%  左/右 %3.0f%%/%3.0f%%  外扩 %.2f/%.2f  脚底 %.0f%%/%.0f%%  -> %s %s %s %s  %s' % (
        tag, m['asym'], m['lr'] * 100, m['rr'] * 100, m['lext'], m['rext'], m['dl'], m['dr'],
        'OK' if r1 else 'FAIL', 'OK' if r2 else 'FAIL', 'OK' if r3 else 'FAIL', 'OK' if r4 else 'FAIL',
        'PASS' if ok else 'FAIL'))
    return ok, m


rows = []
for k, nm in enumerate(NAMES):
    p = os.path.join(RD, '骑姿_%d_原.png' % k)
    if os.path.exists(p):
        ok, m = judge('%d %s' % (k, nm), Image.open(p))
        rows.append((k, nm, ok, m))

print('\n合计 PASS %d/%d' % (sum(1 for r in rows if r[2]), len(rows)))

th, cols, cellw = 240, 5, 200
sheet = Image.new('RGB', (cellw * cols, (th + 18) * ((len(rows) + cols - 1) // cols)), (30, 32, 36))
d = ImageDraw.Draw(sheet)
for i, (k, nm, ok, m) in enumerate(rows):
    im = Image.open(os.path.join(RD, '骑姿_%d_原.png' % k))
    w = int(im.width * th / im.height)
    sc = im.convert('RGBA').resize((w, th), Image.LANCZOS)
    base = Image.new('RGBA', (w, th), (30, 32, 36, 255))
    base.alpha_composite(sc)
    dd = ImageDraw.Draw(base)
    midd = int(m['midx'] / im.width * w)
    dd.line([(midd, 0), (midd, th)], fill=(255, 90, 90, 255))
    yy = int((m['y0'] + m['bh'] * 0.62) / im.height * th)
    dd.line([(0, yy), (w, yy)], fill=(255, 210, 80, 255))
    for fxp, col in ((m['fxL'], (120, 200, 255)), (m['fxR'], (120, 200, 255))):
        px = int(fxp / im.width * w)
        dd.line([(px, th - 14), (px, th)], fill=col)
    px, py = (i % cols) * cellw, (i // cols) * (th + 18)
    sheet.paste(base.convert('RGB'), (px, py + 16))
    d.text((px + 4, py + 2), '%d %s %s' % (k, nm, 'OK' if ok else 'FAIL'),
           fill=(120, 230, 150) if ok else (255, 120, 120))
sheet.save(OUT)
print('对照图', OUT)
