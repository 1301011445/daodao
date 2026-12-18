from PIL import Image
import os, math
BASE=r'F:\Daodao\武器系统\素材'
pts={'brush':(.24,.17),'kubikiribocho':(.29,.69),'nuibari':(.73,.21),'haotianchui':(.73,.60),'master_sword':(.15,.79),'hiramekarei':(.50,.90)}
for id,(gx,gy) in pts.items():
    fn=f'weapon_{id}_single.png' if id=='hiramekarei' else f'weapon_{id}.png'
    im=Image.open(os.path.join(BASE,fn)).convert('RGBA'); W,H=im.size
    cx,cy=int(gx*W),int(gy*H); best=None
    for r in range(0,160,2):
        for ang in range(0,360,6):
            x=int(cx+r*math.cos(math.radians(ang))); y=int(cy+r*math.sin(math.radians(ang)))
            if 0<=x<W and 0<=y<H and im.getpixel((x,y))[3]>200:
                best=(x,y,r); break
        if best: break
    print(id,'best',best, 'norm', (round(best[0]/W,3),round(best[1]/H,3)) if best else None)