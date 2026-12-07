from PIL import Image
import numpy as np, glob
for sp in (8,6,11):
    fs=[rf"F:\Daodao\selfcheck_walk{sp}_{i}.png" for i in range(8)]
    ims=[np.asarray(Image.open(f).convert("RGB")).astype(np.int16) for f in fs]
    print("sp",sp)
    for i in range(8):
        row=[]
        for j in range(8):
            d=(np.abs(ims[i]-ims[j]).max(axis=2)>12).mean()*100
            row.append(f"{d:4.1f}")
        print(" ",i," ".join(row))
