import numpy as np, sys
from PIL import Image
for sp in (10,11,13):
    p=r"F:\Daodao\src\_apk\assets\walk8_%d.png"%sp
    im=Image.open(p).convert("RGBA"); a=np.array(im); W=im.width//8
    out=[]
    for i in range(8):
        f=a[:,i*W:(i+1)*W]; al=f[...,3]
        ys=np.where(al>40)[0]; bot=ys.max()
        band=al[max(0,bot-6):bot+1,:]>40
        mask=band.any(axis=0); cs=[];s=None
        for x in range(len(mask)):
            if mask[x] and s is None: s=x
            elif not mask[x] and s is not None:
                if x-s>=2: cs.append((s,s+x-1))
                s=None
        if s is not None: cs.append((s,len(mask)-1))
        out.append(len(cs))
    print("sp%d clusters/frame=%s"%(sp,out))
