# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw

A = r'F:\Daodao\src\_apk\assets'
CW, CH, TH = 260, 250, 210
SEAT = [0, 0.15, 0.44, 0.24, 0.42, 0.22]
DX = [0, 0.00, 0.12, 0.02, 0.14, 0.02]
NAMES = [None, 'mount_cloud.png', 'mount_horse.png', 'mount_sword.png',
         'mount_deer.png', 'mount_crane.png']
LABELS = ['祥云', '木马', '飞剑', '小鹿', '纸鹤']
S = 3

def render(idx, sp):
    mh = TH * 0.62
    mt = Image.open(A + '\\' + NAMES[idx]).convert('RGBA')
    mw = mh * mt.width / mt.height
    top = -mh * 0.86
    saddle = top + mh * SEAT[idx]
    dx = mw * DX[idx]
    cv = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    x0 = int(CW / 2 - mw / 2 + dx)
    cv.alpha_composite(mt.resize((int(mw), int(mh)), Image.LANCZOS), (x0, int(182 + top)))
    rd = Image.open(A + '\\ride_%d.png' % sp).convert('RGBA')
    beast = idx in (2, 4)
    rh = mh * (0.95 if idx == 2 else (0.86 if idx == 4 else 0.86))
    rw = rh * rd.width / rd.height
    seatR = 0.44 if beast else [0.606, 0.668, 0.680, 0.665, 0.680, 0.652, 0.680,
                               0.579, 0.600, 0.667, 0.680, 0.608, 0.597, 0.680][sp]
    shf = 0.47 if beast else 1.0
    ry = saddle - rh * seatR + (0 if beast else rh * 0.05)
    cut = rd.crop((0, 0, rd.width, int(rd.height * shf)))
    cv.alpha_composite(cut.resize((int(rw), int(rh * shf)), Image.LANCZOS),
                       (int(CW / 2 - rw / 2 + dx), int(182 + ry)))
    out = Image.new('RGB', (CW, CH), (16, 22, 40))
    out.paste(cv, (0, 0), cv)
    out = out.resize((CW * S, CH * S), Image.LANCZOS)
    d = ImageDraw.Draw(out)
    d.text((8, 8), LABELS[idx - 1], fill=(255, 255, 255))
    return out

sheet = Image.new('RGB', (CW * S * 3, CH * S * 2), (8, 10, 24))
for i, idx in enumerate([1, 2, 3, 4, 5]):
    sheet.paste(render(idx, 8), ((i % 3) * CW * S, (i // 3) * CH * S))
sheet.save(r'F:\Daodao\_bak\phone_ride_preview5.png')
print(sheet.size)
