# -*- coding: utf-8 -*-
import numpy as np, os
from PIL import Image
for name in ["walk8_8.png","walk8_11.png","walk8.png"]:
    p=os.path.join(r"F:\Daodao\src\_apk\assets",name)
    im=Image.open(p).convert("RGBA"); a=np.array(im)
    per = 8 if name!="walk8_11.png" else 1
    w=im.width//per
    if w*per != im.width:
        print(name,"非整分",im.size); continue
    cx=[]
    for i in range(per):
        f=a[:, i*w:(i+1)*w]
        al=f[...,3]; ys=np.where(al>40)[0]; bot=ys.max()
        band=al[max(0,bot-6):bot+1,:]>40
        cols=np.where(band.any(axis=0))[0]
        cx.append((cols.min()+cols.max())/2.0)
    print(name, im.size, "步幅=%.1f 高=%d 占比=%.2f%%"%(max(cx)-min(cx), a.shape[0], 100*(max(cx)-min(cx))/a.shape[0]))
