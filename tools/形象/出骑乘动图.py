from PIL import Image
import numpy as np
fr=[Image.open(rf"F:\Daodao\selfcheck_ride_{i}.png").convert("RGB") for i in range(6)]
# 6 帧跨半个呼吸周期(1.85s) → 来回补全：0..5 再 4..1
seq = fr + fr[-2:0:-1]
seq = [im.resize((im.width*2, im.height*2), Image.LANCZOS) for im in seq]
seq[0].save(r"F:\Daodao\骑乘停住动效.gif", save_all=True, append_images=seq[1:], duration=310, loop=0)
print("ok", len(seq))
