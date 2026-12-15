import importlib.util
from PIL import Image
spec=importlib.util.spec_from_file_location("b137", r"F:\Daodao\tools\形象\骨架_v137_分腿.py")
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
for sp in (11,13):
    base=Image.open(r"F:\Daodao\src\_apk\assets\stand_%d.png"%sp).convert("RGBA")
    for smin,spx in ((2.0,0.0),(2.0,4.0),(4.0,8.0)):
        cs=[]
        for i in range(8):
            bob=-m.BOB_PX*__import__("numpy").sin(2*3.14159*2*i/8)
            split=smin+spx*abs(__import__("numpy").cos(2*3.14159*2*i/8))
            fr=m.frame(base,bob,split,1.0).resize((m.W,m.H),Image.LANCZOS)
            cs.append(m.cluster_count(fr))
        print("sp%d %.1f+%.1f -> %s"%(sp,smin,spx,cs))
