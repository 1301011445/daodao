from PIL import Image
for sp in (10,12):
    im=Image.open(r"F:\Daodao\src\_apk\assets\walk8_%d.png.bak_20261213_bone136"%sp).convert("RGBA")
    bg=Image.new("RGBA",(im.width,im.height//2),(235,235,235,255))
    bg.alpha_composite(im.crop((0,0,im.width,im.height//2)))
    bg.convert("RGB").save(r"F:\Daodao\_dump\_old%d.png"%sp)
print("ok")
