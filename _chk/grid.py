from PIL import Image, ImageDraw
import os
W=r'F:\Daodao\武器系统\素材\weapon_sword.png'
im=Image.open(W).convert('RGBA')
bg=Image.new('RGB',im.size,(235,235,235)); bg.paste(im,(0,0),im)
d=ImageDraw.Draw(bg)
w,h=im.size
for i in range(1,10):
    x=int(w*i/10); y=int(h*i/10)
    d.line((x,0,x,h),fill=(255,0,0),width=2); d.line((0,y,w,y),fill=(0,0,255),width=2)
    d.text((x+4,4),f'{i/10:.1f}',fill=(255,0,0)); d.text((4,y+4),f'{i/10:.1f}',fill=(0,0,255))
bg.save(r'F:\Daodao\_chk\sword_grid.png')
