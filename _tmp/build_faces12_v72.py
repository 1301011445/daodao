# -*- coding: utf-8 -*-
"""由 v71 高清抠图重建 sp12 站姿内嵌立绘（280x420），对齐旧帧的头脚位置。"""
from PIL import Image
import numpy as np

V71 = r'F:\Daodao\形象\立绘_少年_20261220\after\少年_立绘_v71_MediaKit抠图.png'
CUR = r'F:\Daodao\_tmp\sp12_probe\FACES_12.webp'
OUT = r'F:\Daodao\_tmp\sp12_probe\FACES_12_new.png'

v = Image.open(V71).convert('RGBA')
va = np.array(v).astype(int)
al = va[:, :, 3] > 20
ys, xs = np.where(al)
vx0, vx1, vy0, vy1 = xs.min(), xs.max(), ys.min(), ys.max()  # 409,847,109,1779
# 深色（鞋/发）底部=鞋底
dark = (va[:, :, 3] > 128) & (va[:, :, :3].max(axis=2) < 90)
dys, dxs = np.where(dark)
v_shoe_bot = dys.max()      # 1777
v_top = vy0                 # 109

c = Image.open(CUR).convert('RGBA')
ca = np.array(c).astype(int)
cdark = (ca[:, :, 3] > 128) & (ca[:, :, :3].max(axis=2) < 90)
cdys, cdxs = np.where(cdark)
# 只看 y<380 的深色（头发+鞋底，白底区域无深色）
c_shoe_bot = cdys.max()     # 404
c_top = np.where(ca[:, :, 3] > 20)[0].min()  # 24
# 旧帧躯干水平中心：取 y=100..300 的平均中心
cs = []
for y in range(100, 300, 4):
    xx = np.where(ca[y, :, 3] > 20)[0]
    if len(xx):
        cs.append((xx.min() + xx.max()) / 2)
c_cx = float(np.mean(cs))

scale = (c_shoe_bot - c_top) / float(v_shoe_bot - v_top)
nw, nh = max(1, round(v.size[0] * scale)), max(1, round(v.size[1] * scale))
small = v.resize((nw, nh), Image.LANCZOS)
# 缩放后的关键点
new_top = v_top * scale
new_cx = ( (vx0 + vx1) / 2.0 ) * scale
dx = c_cx - new_cx
dy = c_top - new_top
canvas = Image.new('RGBA', (280, 420), (0, 0, 0, 0))
canvas.alpha_composite(small, (int(round(dx)), int(round(dy)))) if False else canvas.paste(small, (int(round(dx)), int(round(dy))), small)
canvas.save(OUT)
print('scale %.5f paste offset (%.1f, %.1f) body center %.1f' % (scale, dx, dy, c_cx))

na = np.array(canvas).astype(int)
rgb = na[:, :, :3]; a2 = na[:, :, 3]
mn = rgb.min(axis=2); mx = rgb.max(axis=2)
wm = (a2 > 20) & (mn >= 228) & ((mx - mn) <= 16)
print('new whiteish total', int(wm.sum()), 'bottom y>=370', int(wm[370:].sum()))
ys2, xs2 = np.where(a2 > 20)
print('new bbox', xs2.min(), ys2.min(), xs2.max(), ys2.max())
# 对比旧帧预览
bg = Image.new('RGBA', (280, 420), (60, 160, 200, 255))
cmp_im = Image.new('RGB', (570, 420), (60, 160, 200))
cmp_im.paste(Image.alpha_composite(bg, c).convert('RGB'), (0, 0))
cmp_im.paste(Image.alpha_composite(bg, canvas).convert('RGB'), (290, 0))
cmp_im.save(r'F:\Daodao\_tmp\sp12_probe\old_vs_new_teal.png')
print('saved compare')
