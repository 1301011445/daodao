# -*- coding: utf-8 -*-
from PIL import Image

A = r'F:\Daodao\src\_apk\assets'
T = 700.0
RSEAT = [0.606, 0.668, 0.680, 0.665, 0.680, 0.652, 0.680, 0.579, 0.600, 0.667, 0.680, 0.608, 0.597, 0.680]
MSEAT = {'cloud': 0.15, 'horse': 0.42, 'sword': 0.24, 'deer': 0.34, 'crane': 0.22, 'unicorn': 0.30}
MDX = {'cloud': 0.00, 'horse': 0.06, 'sword': 0.02, 'deer': 0.03, 'crane': 0.02, 'unicorn': 0.00}


def load(n):
    return Image.open(A + '\\' + n).convert('RGBA')


def panel(mount, sp):
    W, H = 520, 820
    bg = Image.new('RGBA', (W, H), (12, 16, 32, 255))
    mh = T * 0.62
    mt = load('mount_' + mount + '.png')
    mw = mh * mt.width / mt.height
    top = -mh * 0.86
    saddle = top + mh * MSEAT[mount]
    ox, oy = W / 2, H - 50
    m = mt.resize((int(mw), int(mh)), Image.LANCZOS)
    bg.alpha_composite(m, (int(ox - mw / 2), int(oy + top)))
    rd = load('ride_%d.png' % sp)
    rh = mh * 0.72
    rw = rh * rd.width / rd.height
    r = rd.resize((int(rw), int(rh)), Image.LANCZOS)
    bg.alpha_composite(r, (int(ox - rw / 2 + mw * MDX[mount]), int(oy + saddle - rh * RSEAT[sp])))
    return bg


items = [('unicorn', 13), ('cloud', 13), ('horse', 13), ('sword', 13), ('deer', 13), ('crane', 13)]
out = Image.new('RGB', (520 * 3, 820 * 2), (10, 14, 30))
for i, (m, sp) in enumerate(items):
    p = panel(m, sp)
    out.paste(p.convert('RGB'), (520 * (i % 3), 820 * (i // 3)))
out.save(r'F:\Daodao\_bak\ride_phone_preview3.png')
print('OK', out.size)
