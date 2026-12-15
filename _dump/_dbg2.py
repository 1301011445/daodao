import importlib.util, numpy as np
from PIL import Image
spec=importlib.util.spec_from_file_location("b137", r"F:\Daodao\tools\形象\骨架_v137_分腿.py")
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
for sp in (11,13):
    base=Image.open(r"F:\Daodao\src\_apk\assets\stand_%d.png"%sp).convert("RGBA")
    a=np.array(base); al=a[...,3]; ys,xs=np.where(al>40); y1=ys.max(); x0=xs.min(); x1=xs.max()
    for yfrom in (y1-12, y1-6):
        band=(al[yfrom:,:]>40).any(axis=0)
        print("sp%d raw yfrom=%d segs=%s"%(sp,yfrom,m._segments(band)))
    # 缩放到 192x384 后（判据量的是缩放后条带）
    r=base.resize((m.W,m.H),Image.LANCZOS); ar=np.array(r); arr=(ar[...,3]>40)
    ys2=np.where(arr)[0]; bot=ys2.max()
    print("sp%d scaled bot=%d segs=%s"%(sp,bot,m._segments((arr[max(0,bot-6):bot+1,:]).any(axis=0))))
