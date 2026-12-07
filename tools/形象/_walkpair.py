from PIL import Image, ImageDraw
import numpy as np
for sp in (8,11):
    fr=[Image.open(rf"F:\Daodao\selfcheck_walk{sp}_{i}.png").convert("RGB") for i in range(8)]
    bbox=None
    for im in fr:
        a=np.asarray(im.convert("L")); ys,xs=np.where(a<250)
        b=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
        bbox=b if bbox is None else (min(bbox[0],b[0]),min(bbox[1],b[1]),max(bbox[2],b[2]),max(bbox[3],b[3]))
    bbox=(max(0,bbox[0]-3),max(0,bbox[1]-3),min(380,bbox[2]+3),min(235,bbox[3]+3))
    fr=[im.crop(bbox) for im in fr]
    w,h=fr[0].size
    for part in (0,1):
        sel=fr[part*4:(part+1)*4]
        out=Image.new("RGB",(w*len(sel),h),(255,255,255))
        for i,im in enumerate(sel): out.paste(im,(i*w,0))
        out=out.resize((int(out.width*1.6),int(out.height*1.6)),Image.LANCZOS)
        out.save(rf"F:\Daodao\_walk{sp}_p{part}.png")
        print(sp,part,out.size)
