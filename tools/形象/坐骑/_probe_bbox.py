from PIL import Image
import os
RAW='F:/Daodao/tools/形象/坐骑/_raw'; B='F:/Daodao/src/桌面分身/_bundle'
jobs=[('ridef_10_raw_new.png','ridef_10.png'),('ridefc10_raw.png','ridefc10.png'),('ridefh10_raw.png','ridefh10.png'),('ridefs10_raw.png','ridefs10.png'),('ridefd10_raw.png','ridefd10.png'),('ridefp10_raw.png','ridefp10.png')]
for src,dst in jobs:
    r=Image.open(os.path.join(RAW,src)).convert('RGB'); rb=r.getdata()
    w,h=r.size; mask=[]
    px=list(rb)
    cols=[any(not(px[y*w+x][0]>235 and px[y*w+x][1]>235 and px[y*w+x][2]>235) for y in range(h)) for x in range(w)]
    rows=[any(not(px[y*w+x][0]>235 and px[y*w+x][1]>235 and px[y*w+x][2]>235) for x in range(w)) for y in range(h)]
    xs=[i for i,v in enumerate(cols) if v]; ys=[i for i,v in enumerate(rows) if v]
    raws=(xs[-1]-xs[0], ys[-1]-ys[0]) if xs else (0,0)
    im=Image.open(os.path.join(B,dst)); a=im.getchannel('A'); m=a.point(lambda v:255 if v>40 else 0)
    bb=m.getbbox()
    print(dst,'raw非白bbox',raws,'proc',im.size,'bbox',bb)
