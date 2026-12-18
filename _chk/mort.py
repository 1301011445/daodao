from PIL import Image, ImageDraw
import os, math
BASE=r'F:\Daodao\src\桌面分身\_bundle'; WBASE=r'F:\Daodao\武器系统\素材'
face=Image.open(os.path.join(BASE,'face_0.png')).convert('RGBA'); H=420; fh=H; fw=int(face.width*H/face.height); face=face.resize((fw,fh),Image.LANCZOS)
w0=Image.open(os.path.join(WBASE,'weapon_mortal_blade.png')).convert('RGBA'); wh=int(fh*0.40); ww=int(wh*w0.width/w0.height); w0=w0.resize((ww,wh),Image.LANCZOS)
out=Image.new('RGB',(6*220,240),(240,240,240)); d=ImageDraw.Draw(out)
for k,rot in enumerate([120,140,160,180,200,220]):
    canvas=Image.new('RGBA',(int(fw*2.0),int(fh*1.25)),(228,228,228,255)); ox=int(fw*0.5); oy=int(fh*0.08); canvas.alpha_composite(face,(ox,oy))
    r=w0.rotate(-rot,resample=Image.BICUBIC,expand=True); gx=.24*ww; gy=.76*wh; cx=ww/2; cy=wh/2; th=math.radians(rot); dx=gx-cx; dy=gy-cy
    rgx=r.width/2+dx*math.cos(th)-dy*math.sin(th); rgy=r.height/2+dx*math.sin(th)+dy*math.cos(th)
    px=ox+.7326*fw; py=oy+.54*fh; canvas.alpha_composite(r,(int(px-rgx),int(py-rgy)))
    c=canvas.convert('RGB').resize((210,225),Image.LANCZOS); out.paste(c,(k*220+5,15)); d.text((k*220+8,2),f'rot={rot}',fill=(0,0,0))
out.save(r'F:\Daodao\_chk\mortal_rot_test.png'); print('ok')
