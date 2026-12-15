import importlib.util, numpy as np
from PIL import Image
spec=importlib.util.spec_from_file_location("b136", r"F:\Daodao\tools\形象\骨架_v136_走路.py")
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

def clu(img):
    a=np.array(img.convert("RGBA")); al=a[...,3]
    ys=np.where(al>40)[0]
    if len(ys)==0: return 0
    bot=ys.max(); band=al[max(0,bot-6):bot+1,:]>40
    mask=band.any(axis=0); n=0; s=None
    for x in range(len(mask)):
        if mask[x] and s is None: s=x
        elif not mask[x] and s is not None:
            if x-s>=2: n+=1
            s=None
    if s is not None: n+=1
    return n

for sp in (11,13):
    base=Image.open(r"F:\Daodao\src\_apk\assets\stand_%d.png"%sp).convert("RGBA")
    best=None
    for smin in (0.5,1.0,1.5,2.0):
        for spx in (0.0,1.0,2.0,3.0,4.0,5.0):
            ok=True; splits=0
            for i in range(8):
                bob=-m.BOB_PX*np.sin(2*np.pi*2*i/8)
                split=smin+spx*abs(np.cos(2*np.pi*2*i/8))
                dx=1.0*np.sin(2*np.pi*i/8)
                fr=m.warp_frame(base,bob,split,dx).resize((m.W,m.H),Image.LANCZOS)
                c=clu(fr)
                if c not in (1,2): ok=False; break
                if c==2: splits+=1
            if ok and splits>=2:
                best=(smin,spx); break
        if best: break
    print("sp%d best split_min=%s split=%s"%(sp,best[0] if best else None,best[1] if best else None))
