import glob,os,re,time
import numpy as np
from PIL import Image
rend={}
for p in sorted(glob.glob(r"F:\Daodao\selfcheck_walk*.png")):
    mm=re.match(r"selfcheck_walk(\d+)",os.path.basename(p))
    if not mm: continue
    a=np.asarray(Image.open(p).convert("RGBA")); m=a[:,:,3]>=200
    if m.sum()==0: continue
    ys=np.where(m.any(axis=1))[0]
    rend.setdefault(mm.group(1),[]).append(int(a.shape[0]-1-ys.max()))
for k in sorted(rend): print("sp%-3s gaps=%s"%(k,sorted(rend[k])))
