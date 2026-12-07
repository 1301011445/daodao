from PIL import Image
import glob
for sp in (8,6,11,2,0):
    fs=sorted(glob.glob(rf"F:\Daodao\selfcheck_walk{sp}_*.png"))
    fs=[f for f in fs if f.split('_')[-1][0].isdigit()]
    if len(fs)<4: 
        print("skip",sp,len(fs)); continue
    fr=[Image.open(f).convert("RGB") for f in fs]
    # 裁掉大片空白，放大 2.5 倍
    import numpy as np
    bbox=None
    for im in fr:
        a=np.asarray(im.convert("L")); ys,xs=np.where(a<250)
        b=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
        bbox=b if bbox is None else (min(bbox[0],b[0]),min(bbox[1],b[1]),max(bbox[2],b[2]),max(bbox[3],b[3]))
    pad=6
    bbox=(max(0,bbox[0]-pad),max(0,bbox[1]-pad),min(fr[0].width,bbox[2]+pad),min(fr[0].height,bbox[3]+pad))
    fr=[im.crop(bbox) for im in fr]
    big=[im.resize((im.width*3,im.height*3),Image.LANCZOS) for im in fr]
    big[0].save(rf"F:\Daodao\_walk{sp}.gif",save_all=True,append_images=big[1:],duration=90,loop=0)
    print("gif",sp,len(fr),big[0].size)
