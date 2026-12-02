# -*- coding: utf-8 -*-
from PIL import Image

A = r'F:\Daodao\src\_apk\assets'
T = 640.0
RSEAT = [0.606, 0.668, 0.680, 0.665, 0.680, 0.652, 0.680, 0.579, 0.600, 0.667, 0.680, 0.608, 0.597, 0.680]
MSEAT = {'horse': 0.44, 'unicorn': 0.30}
MDX = {'horse': 0.08, 'unicorn': 0.0}


def load(n):
    return Image.open(A + '\\' + n).convert('RGBA')


def panel(mount, rider, is_ride, W=560, H=840):
    bg = Image.new('RGBA', (W, H), (14, 18, 36, 255))
    mh = T * 0.62
    mt = load('mount_' + mount + '.png')
    mw = mh * mt.width / mt.height
    top = -mh * 0.86
    ox, oy = W / 2, H - 40
    m = mt.resize((int(mw), int(mh)), Image.LANCZOS)
    bg.alpha_composite(m, (int(ox - mw / 2), int(oy + top)))
    rd = load(rider)
    if is_ride:
        rh = mh * 0.72
        rw = rh * rd.width / rd.height
        r = rd.resize((int(rw), int(rh)), Image.LANCZOS)
        bg.alpha_composite(r, (int(ox - rw / 2 + mw * MDX[mount]), int(oy + top + mh * MSEAT[mount] - rh * RSEAT[13])))
    else:
        rh = T
        rw = rh * rd.width / rd.height
        r = rd.resize((int(rw), int(rh)), Image.LANCZOS)
        bg.alpha_composite(r, (int(ox - rw / 2), int(oy - rh)))
    return bg


a = panel('unicorn', 'stand_13.png', False)
b = panel('horse', 'ride_13.png', True)
c = panel('unicorn', 'ride_13.png', True)
out = Image.new('RGB', (560 * 3, 840), (10, 14, 30))
for i, p in enumerate([a, b, c]):
    out.paste(p.convert('RGB'), (560 * i, 0))
out.save(r'F:\Daodao\_bak\ride_before_after.png')
print('OK', out.size)
