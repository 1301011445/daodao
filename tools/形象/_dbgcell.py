from PIL import Image
import numpy as np
im=Image.open(r"F:\Daodao\_gen\walk8_8_sheet.png").convert("RGB")
W,H=im.size; cw=W//8
Image.fromarray(np.asarray(im.crop((cw,0,2*cw,H)))).save(r"F:\Daodao\_gen\_cell2_raw.png")
a=np.asarray(im.crop((cw,0,2*cw,H)).convert("L"))
ys,xs=np.where(a<245)
print("cell2 dark bbox", xs.min(),xs.max(),ys.min(),ys.max())
