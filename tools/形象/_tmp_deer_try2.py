# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw

A = r'F:\Daodao\src\_apk\assets'
CW, CH, TH = 260, 250, 210
S = 4

def render(mountfile, mseat, mdx, sp, rhf, shf, seatR, tag):
    mh = TH * 0.62
    mt = Image.open(A + '\\' + mountfile).convert('RGBA')
    mw = mh * mt.width / mt.height
    top = -mh * 0.86
    saddle = top + mh * mseat
    cv = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    cv.alpha_composite(mt.resize((int(mw), int(mh)), Image.LANCZOS),
                       (int(CW / 2 - mw / 2 + mw * mdx), int(182 + top)))
    rd = Image.open(A + '\\ride_%d.png' % sp).convert('RGBA')
    rh = mh * rhf
    rw = rh * rd.width / rd.height
    cut = rd.crop((0, 0, rd.width, int(rd.height * shf)))
    cv.alpha_composite(cut.resize((int(rw), int(rh * shf)), Image.LANCZOS),
                       (int(CW / 2 - rw / 2 + mw * mdx), int(182 + saddle - rh * seatR)))
    out = Image.new('RGB', (CW, CH), (16, 22, 40))
    out.paste(cv, (0, 0), cv)
    out = out.resize((CW * S, CH * S), Image.LANCZOS)
    d = ImageDraw.Draw(out)
    d.text((8, 8), tag, fill=(255, 255, 0))
    return out

rows = [
    ('mount_deer.png', 0.44, 0.42, 0.70, 0.47, 'dx0.42'),
    ('mount_deer.png', 0.46, 0.52, 0.70, 0.47, 'dx0.52'),
    ('mount_deer.png', 0.44, 0.42, 0.86, 0.50, 'dx0.42 rh0.86'),
]
W2 = CW * S * 3
sheet = Image.new('RGB', (W2, CH * S), (8, 10, 24))
for i, (f, seat, dx, rhf, shf, tag) in enumerate(rows):
    sheet.paste(render(f, seat, dx, 8, rhf, shf, 0.44, tag), (i * CW * S, 0))
sheet.save(r'F:\Daodao\_bak\deer_try2.png')
print(sheet.size)
