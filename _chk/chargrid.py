from PIL import Image, ImageDraw
import os
BASE=r'F:\Daodao\src\桌面分身\_bundle'
out=[]
for idx in (1,2,8,10):
    im=Image.open(os.path.join(BASE,f'face_{idx}.png')).convert('RGBA')
    s=520/im.height; w=int(im.width*s); im=im.resize((w,520),Image.LANCZOS)
    bg=Image.new('RGB',(w+50,560),(245,245,245)); d=ImageDraw.Draw(bg); bg.paste(im,(40,20),im)
    for j in range(1,10):
        x=40+int(w*j/10); d.line((x,20,x,540),fill=(0,120,255),width=1); d.text((x-8,2),f'.{j}',fill=(0,80,200))
        y=20+int(520*j/10); d.line((40,y,40+w,y),fill=(0,120,255),width=1); d.text((2,y-5),f'.{j}',fill=(0,80,200))
    d.text((50,542),f'face_{idx} {w}x520',fill=(0,0,0)); out.append(bg)
W=sum(i.width for i in out); sheet=Image.new('RGB',(W,560),(255,255,255)); x=0
for i in out: sheet.paste(i,(x,0)); x+=i.width
sheet.save(r'F:\Daodao\_chk\char_grid.png'); print('ok',W)
