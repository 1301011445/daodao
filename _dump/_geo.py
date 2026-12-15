from PIL import Image
import numpy as np
for sp in (10,11,12,13,9):
    im=Image.open(r"F:\Daodao\src\_apk\assets\stand_%d.png"%sp).convert("RGBA")
    a=np.array(im); al=a[...,3]
    ys,xs=np.where(al>40)
    y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
    bot=y1; band=al[max(0,bot-6):bot+1,:]>40; mask=band.any(axis=0)
    segs=[];s=None
    for x in range(len(mask)):
        if mask[x] and s is None: s=x
        elif not mask[x] and s is not None:
            if x-s>=2: segs.append((s,x-1))
            s=None
    if s is not None: segs.append((s,len(mask)-1))
    print("sp%d size=%s bodyH=%d width=%d bottomSegs=%s"%(sp,im.size,y1-y0+1,x1-x0+1,segs))
