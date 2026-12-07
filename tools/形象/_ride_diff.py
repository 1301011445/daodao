from PIL import Image
import numpy as np
ims=[np.asarray(Image.open(rf"F:\Daodao\selfcheck_ride_{i}.png").convert("RGB")).astype(np.int16) for i in range(6)]
for i in range(6):
    row=[]
    for j in range(6):
        d=np.abs(ims[i]-ims[j]).max(axis=2)
        row.append(f"{(d>12).mean()*100:5.1f}")
    print(i," ".join(row))
