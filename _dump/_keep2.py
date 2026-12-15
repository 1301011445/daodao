import importlib.util, numpy as np
from PIL import Image
spec=importlib.util.spec_from_file_location("b137", r"F:\Daodao\tools\形象\骨架_v137_分腿.py")
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

def keep2(img):
    """底带只留最宽的两段（两脚），其余碎岛/道具清掉"""
    a=np.array(img.convert("RGBA")); al=a[...,3]
    ys=np.where(al>40)[0]; bot=ys.max(); yf=max(0,bot-12)
    band=(al[yf:,:]>40).any(axis=0)
    segs=m._segments(band)
    keep=sorted(segs,key=lambda s:-(s[1]-s[0]))[:2]
    for s0,s1 in segs:
        if (s0,s1) not in keep:
            a[yf:,s0:s1+1]=0
    return Image.fromarray(a)

for sp in (11,13):
    base=Image.open(r"F:\Daodao\src\_apk\assets\stand_%d.png"%sp).convert("RGBA")
    for smin,spx in ((0.0,0.0),(1.0,2.0),(2.0,3.0)):
        out=[]
        for i in range(8):
            bob=-m.BOB_PX*np.sin(2*np.pi*2*i/8)
            split=smin+spx*abs(np.cos(2*np.pi*2*i/8))
            fr=m.frame(base,bob,split,1.0)
            fr=keep2(fr.resize((m.W,m.H),Image.LANCZOS))
            out.append(m.cluster_count(fr))
        print("sp%d %.1f+%.1f keep2 -> %s"%(sp,smin,spx,out))
