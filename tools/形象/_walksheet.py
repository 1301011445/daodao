from PIL import Image, ImageDraw
import glob, numpy as np
for sp in (8,6,11):
    fs=sorted(glob.glob(rf"F:\Daodao\selfcheck_walk{sp}_*.png"))
    fs=[f for f in fs if f.split('_')[-1][0].isdigit()]
    fr=[Image.open(f).convert("RGB") for f in fs]
    bbox=None
    for im in fr:
        a=np.asarray(im.convert("L")); ys,xs=np.where(a<250)
        b=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
        bbox=b if bbox is None else (min(bbox[0],b[0]),min(bbox[1],b[1]),max(bbox[2],b[2]),max(bbox[3],b[3]))
    bbox=(max(0,bbox[0]-4),max(0,bbox[1]-4),min(fr[0].width,bbox[2]+4),min(fr[0].height,bbox[3]+4))
    fr=[im.crop(bbox) for im in fr]
    w,h=fr[0].size
    k=2
    out=Image.new("RGB",(w*k*len(fr),h*k+18),(255,255,255))
    d0=ImageDraw.Draw(out)
    for i,im in enumerate(fr):
        out.paste(im.resize((w*k,h*k),Image.LANCZOS),(i*w*k,18))
        d0.text((i*w*k+6,3),str(i),fill=(0,0,0))
    out.save(rf"F:\Daodao\_walk{sp}_sheet.png")
    print(sp,out.size, "content h:", [int((np.asarray(im.convert("L"))<250).sum()) for im in fr][:8])
