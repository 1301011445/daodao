# -*- coding: utf-8 -*-
from PIL import Image

A = r'F:\Daodao\src\_apk\assets'
T = 700.0        # 目标身高（预览用）

def load(n):
    return Image.open(A + '\\' + n).convert('RGBA')

def panel(kind, mount_file, rider_file):
    W, H = 560, 900
    bg = Image.new('RGBA', (W, H), (12, 16, 32, 255))
    mh = T * 0.62
    mt = load(mount_file)
    mw = mh * mt.width / mt.height
    top = -mh * 0.86
    saddle = top + mh * 0.36
    ox, oy = W / 2, H - 60
    m = mt.resize((int(mw), int(mh)), Image.LANCZOS)
    bg.alpha_composite(m, (int(ox - mw / 2), int(oy + top)))
    if kind == 'old':
        r = load(rider_file)
        rh = T
        rw = rh * r.width / r.height
        rr = r.resize((int(rw), int(rh)), Image.LANCZOS)
        bg.alpha_composite(rr, (int(ox - rw / 2), int(oy - rh)))
    else:
        r = load(rider_file)
        rh = mh * 0.72
        rw = rh * r.width / r.height
        rr = r.resize((int(rw), int(rh)), Image.LANCZOS)
        bg.alpha_composite(rr, (int(ox - rw / 2 - T * 0.02), int(oy + saddle - rh * 0.64)))
    return bg

p1 = panel('old', 'mount_unicorn.png', 'stand_13.png')
p2 = panel('new', 'mount_sword.png', 'ride_13.png')
p3 = panel('new', 'mount_horse.png', 'ride_13.png')
out = Image.new('RGB', (560 * 3, 900), (10, 14, 30))
for i, p in enumerate([p1, p2, p3]):
    out.paste(p.convert('RGB'), (560 * i, 0))
out.save(r'F:\Daodao\_bak\ride_phone_preview.png')
print('OK', out.size)
