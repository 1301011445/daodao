from PIL import Image, ImageDraw
import os
BASE=r'F:\Daodao\武器系统\素材'
IDS=['sword','brush','fan','ruler','scissors','nail','samehada','kubikiribocho','nuibari','kabutowari','shibuki','hiramekarei','kiba','haotianchui','kusabimaru','mortal_blade','open_gate','qianjisan','master_sword']
GX=[0.79,0.32,0.44,0.20,0.50,0.53,0.20,0.29,0.73,0.77,0.75,0.82,0.80,0.84,0.70,0.24,0.16,0.88,0.15]
GY=[0.19,0.30,0.69,0.28,0.75,0.55,0.25,0.69,0.21,0.24,0.20,0.80,0.78,0.72,0.27,0.76,0.29,0.11,0.79]
cell=230; cols=5; rows=4
sheet=Image.new('RGB',(cols*cell,rows*(cell+24)),(245,245,245)); d=ImageDraw.Draw(sheet)
for k,id in enumerate(IDS):
    im=Image.open(os.path.join(BASE,f'weapon_{id}.png')).convert('RGBA')
    im.thumbnail((cell-10,cell-10),Image.LANCZOS)
    x0=(k%cols)*cell+(cell-im.width)//2; y0=(k//cols)*(cell+24)+24+(cell-im.height)//2
    sheet.paste(im,(x0,y0),im)
    gx=x0+int(GX[k]*im.width); gy=y0+int(GY[k]*im.height)
    d.line((gx-8,gy,gx+8,gy),fill=(255,0,0),width=2); d.line((gx,gy-8,gx,gy+8),fill=(255,0,0),width=2)
    d.rectangle(((k%cols)*cell,(k//cols)*(cell+24),(k%cols)*cell+cell,(k//cols)*(cell+24)+20),fill=(0,0,0)); d.text(((k%cols)*cell+3,(k//cols)*(cell+24)+3),id,fill=(255,255,0))
sheet.save(r'F:\Daodao\_chk\wpn_grips_big.png'); print('ok')
