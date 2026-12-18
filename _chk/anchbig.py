from PIL import Image, ImageDraw
import os
BASE=r'F:\Daodao\src\桌面分身\_bundle'
AX=[0.7326,0.7292,0.7197,0.7378,0.7108,0.7278,0.6452,0.7532,0.7143,0.7537,0.7580,0.8482,0.6893,0.7536]
AY=[0.5400,0.5601,0.5391,0.5255,0.5092,0.5242,0.5195,0.5349,0.5455,0.5157,0.5352,0.5455,0.5509,0.5349]
th=380; cols=7; rows=2; cw,ch=230,430
sheet=Image.new('RGB',(cols*cw,rows*ch),(235,235,235)); d=ImageDraw.Draw(sheet)
for i in range(14):
    im=Image.open(os.path.join(BASE,f'face_{i}.png')).convert('RGBA')
    bw=int(im.width*th/im.height); f=im.resize((bw,th),Image.LANCZOS)
    x0=(i%cols)*cw+(cw-bw)//2; y0=(i//cols)*ch+35
    sheet.paste(f,(x0,y0),f)
    ax=int(x0+AX[i]*bw); ay=int(y0+AY[i]*th)
    d.line((ax-12,ay,ax+12,ay),fill=(255,0,0),width=2); d.line((ax,ay-12,ax,ay+12),fill=(255,0,0),width=2)
    d.rectangle(((i%cols)*cw,(i//cols)*ch,(i%cols)*cw+140,(i//cols)*ch+22),fill=(0,0,0)); d.text(((i%cols)*cw+3,(i//cols)*ch+4),f'{i} ax={AX[i]:.2f}',fill=(255,255,0))
sheet.save(r'F:\Daodao\_chk\char_anchors_big.png'); print('ok')
