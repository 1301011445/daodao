from PIL import Image
import numpy as np
for sp in (8,):
    for i in range(8):
        a=np.asarray(Image.open(rf"F:\Daodao\selfcheck_walk{sp}_{i}.png").convert("RGBA"))
        al=a[:,:,3]
        ys,xs=np.where(al>200)
        # 最低一行里，alpha>40 的零散像素也算
        ys2,_=np.where(al>40)
        print(f"f{i+1} 实心 bbox y {ys.min()}~{ys.max()} x {xs.min()}~{xs.max()} | 淡边 ymax {ys2.max()} | 淡边像素 {int(((al>0)&(al<40)).sum())}")
