from PIL import Image
fr=[Image.open(rf"F:\Daodao\selfcheck_walk8_{i}.png").convert("RGBA") for i in range(8)]
# 裁同一框，白底
box=(110,20,265,232)
out=[]
for im in fr:
    c=im.crop(box)
    bg=Image.new("RGB",c.size,(255,255,255)); bg.paste(c,(0,0),c)
    out.append(bg.resize((c.width*3,c.height*3),Image.LANCZOS))
out[0].save(r"F:\Daodao\走路动效.gif",save_all=True,append_images=out[1:],duration=105,loop=0)
print("ok")
