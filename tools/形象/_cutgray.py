from PIL import Image
import glob
fs=sorted(glob.glob(r"F:\Daodao\_gen\cut8\walk8_8_*.png"))
fr=[Image.open(f).convert("RGBA") for f in fs]
seq=[]
for im in fr:
    bg=Image.new("RGB",im.size,(120,120,130)); bg.paste(im,(0,0),im); seq.append(bg)
k=1.2
big=[im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS) for im in seq]
w,h=big[0].size
sheet=Image.new("RGB",(w*4,h*2),(120,120,130))
for i,im in enumerate(big): sheet.paste(im,((i%4)*w,(i//4)*h))
sheet.save(r"F:\Daodao\_gen\walk8_8_gray.png")
print(sheet.size)
