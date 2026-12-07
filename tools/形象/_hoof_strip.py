from PIL import Image
import numpy as np
ims=[Image.open(rf"F:\Daodao\selfcheck_ride_{i}.png").convert("RGB") for i in range(6)]
W,H=ims[0].size
strips=[]
for i,im in enumerate(ims):
    s=im.crop((0,H-70,W,H)).copy()
    # 画一条参考线：y = H-3
    from PIL import ImageDraw
    d=ImageDraw.Draw(s); d.line([(0,67),(W,67)],fill=(255,0,0),width=1)
    strips.append(s)
out=Image.new("RGB",(W,(70+4)*6),(255,255,255))
for i,s in enumerate(strips):
    out.paste(s,(0,i*(74)))
out=out.resize((W*2,out.height*2),Image.NEAREST)
out.save(r"F:\Daodao\_hoof_strip.png")
print("saved", out.size)
