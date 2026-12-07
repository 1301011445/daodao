# -*- coding: utf-8 -*-
import numpy as np, os
from PIL import Image
for name in ["walk8.png","walk8_10.png"]:
    p=os.path.join(r"F:\Daodao\src\_apk\assets",name)
    im=Image.open(p).convert("RGBA"); a=np.array(im)
    w=im.width//8
    xs=[]
    for i in range(8):
        f=a[:, i*w:(i+1)*w]
        al=f[...,3]
        ys=np.where(al>40)[0]
        bot=ys.max()
        band=al[max(0,bot-8):bot+1,:]>40
        cols=np.where(band.any(axis=0))[0]
        xs.append(((cols.min()+cols.max())/2.0, bot, (cols.min(),cols.max())))
    cx=[x[0] for x in xs]
    print(name, im.size, "frame_w", w)
    for i,x in enumerate(xs): print("  f%d cx=%.1f bottom=%d span=%s"%(i,x[0],x[1],x[2]))
    print("  步幅(脚底cx极差)=%.1fpx  内容高=%.0f  占比=%.2f%%"%(max(cx)-min(cx), a.shape[0], 100*(max(cx)-min(cx))/a.shape[0]))
