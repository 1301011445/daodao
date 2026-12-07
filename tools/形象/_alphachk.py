from PIL import Image
import numpy as np
for i in (1,2,5):
    im=Image.open(rf"F:\Daodao\_gen\cut8\walk8_8_{i}.png")
    a=np.asarray(im)
    al=a[:,:,3]
    print(i, im.size, "alpha0=%.1f%% full=%.1f%% mid=%.1f%%"%((al==0).mean()*100,(al==255).mean()*100,((al>0)&(al<255)).mean()*100))
    ys,xs=np.where(al>100); print("   bbox",xs.min(),xs.max(),ys.min(),ys.max())
