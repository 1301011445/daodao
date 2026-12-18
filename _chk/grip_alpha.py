from PIL import Image
import os
BASE=r'F:\Daodao\武器系统\素材'
IDS=['sword','brush','fan','ruler','scissors','nail','samehada','kubikiribocho','nuibari','kabutowari','shibuki','hiramekarei','kiba','haotianchui','kusabimaru','mortal_blade','open_gate','qianjisan','master_sword']
GX=[0.79,0.24,0.375,0.20,0.50,0.53,0.20,0.29,0.73,0.77,0.75,0.50,0.66,0.73,0.70,0.24,0.16,0.84,0.15]
GY=[0.19,0.17,0.65,0.28,0.75,0.55,0.25,0.69,0.21,0.24,0.20,0.90,0.88,0.60,0.27,0.76,0.29,0.18,0.79]
for i,id in enumerate(IDS):
    fn=f'weapon_{id}_single.png' if id in ('hiramekarei','kiba') else f'weapon_{id}.png'
    im=Image.open(os.path.join(BASE,fn)).convert('RGBA')
    x=int(GX[i]*im.width); y=int(GY[i]*im.height)
    al=im.getpixel((x,y))[3]
    # max alpha in 5x5 around
    mx=max(im.getpixel((min(im.width-1,max(0,x+dx)),min(im.height-1,max(0,y+dy))))[3] for dx in range(-3,4) for dy in range(-3,4))
    print(f'{id:14s} {im.size} img=({GX[i]:.2f},{GY[i]:.2f}) alpha={al} near={mx}')