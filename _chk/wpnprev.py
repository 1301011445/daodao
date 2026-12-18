from PIL import Image, ImageDraw
import os
BASE=r'F:\Daodao\src\桌面分身\_bundle'
W=r'F:\Daodao\武器系统\素材\weapon_sword.png'
WPN_AX=[0.7326,0.7292,0.7197,0.7378,0.7108,0.7278,0.6452,0.7532,0.7143,0.7537,0.7580,0.8482,0.6893,0.7536]
WPN_AY=[0.5400,0.5601,0.5391,0.5255,0.5092,0.5242,0.5195,0.5349,0.5455,0.5157,0.5352,0.5455,0.5509,0.5349]
w=Image.open(W).convert('RGBA')
# crop transparent margins
bbox=w.split()[3].getbbox(); print('wpn bbox',bbox)
w=w.crop(bbox)
print('face dims:')
for i in range(14):
    p=os.path.join(BASE,f'face_{i}.png'); im=Image.open(p).convert('RGBA')
    print(i,im.size)
# sheet 7 cols
cellW,cellH=260,360
sheet=Image.new('RGB',(7*cellW,2*cellH),(225,228,232))
for i in range(14):
    im=Image.open(os.path.join(BASE,f'face_{i}.png')).convert('RGBA')
    targetH=300; baseW=int(im.width*targetH/im.height)
    face=im.resize((baseW,targetH),Image.LANCZOS)
    canvas=Image.new('RGBA',(cellW,cellH),(0,0,0,0))
    ox=(cellW-baseW)//2; oy=cellH-targetH-20
    canvas.alpha_composite(face,(ox,oy))
    ax=ox+int(WPN_AX[i]*baseW); ay=oy+int(WPN_AY[i]*targetH)
    wh=targetH*0.40; ww=wh*w.width/w.height
    ws=w.resize((max(8,int(ww)),max(8,int(wh))),Image.LANCZOS)
    # weapon local canvas big enough
    big=Image.new('RGBA',(1000,1000),(0,0,0,0))
    # rect top-left at -0.30wW,-0.72h relative to hand -> place in big at hand (500,500)
    big.alpha_composite(ws,(int(500-0.30*ws.width),int(500-0.72*ws.height)))
    rot=big.rotate(-24,resample=Image.BICUBIC,center=(500,500))
    canvas.alpha_composite(rot,(ax-500,ay-500))
    # draw hand cross
    d=ImageDraw.Draw(canvas); d.line((ax-5,ay,ax+5,ay),fill=(255,0,0,255),width=1); d.line((ax,ay-5,ax,ay+5),fill=(255,0,0,255),width=1)
    sheet.paste(canvas,( (i%7)*cellW, (i//7)*cellH ),canvas)
sheet.save(r'F:\Daodao\_chk\武器当前姿势预览.png')
