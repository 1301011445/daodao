from PIL import Image, ImageDraw
import numpy as np
for sp in (8,11,6):
    fr=[Image.open(rf"F:\Daodao\selfcheck_walk{sp}_{i}.png").convert("RGB") for i in range(8)]
    bbox=None
    for im in fr:
        a=np.asarray(im.convert("L")); ys,xs=np.where(a<250)
        b=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
        bbox=b if bbox is None else (min(bbox[0],b[0]),min(bbox[1],b[1]),max(bbox[2],b[2]),max(bbox[3],b[3]))
    bbox=(max(0,bbox[0]-4),max(0,bbox[1]-4),min(380,bbox[2]+4),min(235,bbox[3]+4))
    fr=[im.crop(bbox) for im in fr]
    # 底部画一条参考线，看脚是否钉地
    fr2=[]
    for im in fr:
        im=im.copy(); d=ImageDraw.Draw(im); d.line([(0,im.height-3),(im.width,im.height-3)],fill=(255,0,0),width=1)
        fr2.append(im)
    k=3
    big=[im.resize((im.width*k,im.height*k),Image.LANCZOS) for im in fr2]
    big[0].save(rf"F:\Daodao\_walk{sp}_new.gif",save_all=True,append_images=big[1:],duration=105,loop=0)
    w,h=big[0].size
    sheet=Image.new("RGB",(w*4,h*2),(255,255,255))
    for i,im in enumerate(big): sheet.paste(im,((i%4)*w,(i//4)*h))
    sheet.save(rf"F:\Daodao\_walk{sp}_new.png")
    print(sp, sheet.size)
