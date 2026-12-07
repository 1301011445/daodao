from PIL import Image
import glob
for f in [r"F:\Daodao\src\桌面分身\_bundle\walk8_8_1.png", r"F:\Daodao\src\桌面分身\_bundle\walk8_11_1.png", r"F:\Daodao\src\桌面分身\_bundle\walk8_6_1.png"]:
    im=Image.open(f); print(f.split("\\")[-1], im.size, im.mode)
    a=im.convert("RGBA"); import numpy as np
    ys,xs=np.where(np.asarray(a)[:,:,3]>20); print("  content", xs.max()-xs.min()+1, ys.max()-ys.min()+1)
