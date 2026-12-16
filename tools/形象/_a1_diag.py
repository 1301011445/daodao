# -*- coding: utf-8 -*-
import os, sys
import numpy as np
from PIL import Image, ImageDraw
B = r'F:\Daodao\src\桌面分身\_bundle'
names = ['face_0.png','face_11.png','face_12.png','face_5.png','face_7.png']
ims = []
for nm in names:
    im = Image.open(os.path.join(B, nm)).convert('RGBA')
    a = np.asarray(im); m = a[...,3] >= 200
    ys, xs = np.where(m); x0,y0,x1,y1 = xs.min(),ys.min(),xs.max(),ys.max()
    H = y1-y0+1
    widths = np.array([(lambda c: c.max()-c.min()+1 if c.size else 0)(np.where(m[y])[0]) for y in range(y0,y1+1)])
    topwin = max(3,int(H*0.22)); hw = widths[:topwin].max()
    neck = None
    for i in range(int(topwin*0.45), int(H*0.6)):
        if 0 < widths[i] < 0.55*hw: neck = i; break
    crop = im.crop((max(0,x0-10), max(0,y0-10), min(im.width,x1+10), min(im.height,y1+10)))
    sc = 420.0 / crop.height
    crop = crop.resize((max(1,int(crop.width*sc)), 420), Image.LANCZOS)
    bg = Image.new('RGB', crop.size, (235,235,240)); bg.paste(crop, (0,0), crop)
    d = ImageDraw.Draw(bg)
    if neck is not None:
        yy = int((y0 - (y0-10) + neck)*sc)
        d.line([(0,yy),(bg.width,yy)], fill=(255,0,0), width=2)
    gi = int((10 + H/7.4)*sc)
    d.line([(0,gi),(bg.width,gi)], fill=(0,160,0), width=1)
    d.text((4,4), nm, fill=(0,0,0))
    ims.append(bg)
W = sum(i.width+8 for i in ims)
sheet = Image.new('RGB',(W,420),(255,255,255)); x=0
for i in ims: sheet.paste(i,(x,0)); x+=i.width+8
out = r'F:\Daodao\tools\形象\_a1_diag.png'
sheet.save(out); print('SAVED', sheet.size)
