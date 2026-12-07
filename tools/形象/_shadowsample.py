from PIL import Image
import numpy as np
im=np.asarray(Image.open(r"F:\Daodao\_gen\_cell2_raw.png").convert("RGB")).astype(int)
H,W,_=im.shape
# 底部 40 行里、非白的地方取样
band=im[H-45:H-5]
L=band.mean(axis=2); S=band.max(axis=2)-band.min(axis=2)
m=(L<250)
print("band pixels", m.sum())
import collections
vals=L[m].astype(int); sats=S[m].astype(int)
print("L hist", np.histogram(vals,bins=[0,60,100,140,180,210,230,240,250])[0])
print("S hist", np.histogram(sats,bins=[0,6,12,20,30,60,255])[0])
