from PIL import Image
import numpy as np
for sp in (10,12):
    im=Image.open(r"F:\Daodao\src\_apk\assets\walk8_%d.png"%sp).convert("RGBA")
    bg=Image.new("RGBA",(im.width,im.height//2),(235,235,235,255))
    half=im.crop((0,0,im.width,im.height//2))
    bg.alpha_composite(half)
    bg.convert("RGB").save(r"F:\Daodao\_dump\_prev%d.png"%sp)
    print("prev%d ok"%sp)
