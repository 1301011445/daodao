from PIL import Image, ImageDraw
import os, math
BASE=r'F:\Daodao\src\桌面分身\_bundle'; WBASE=r'F:\Daodao\武器系统\素材'; SBASE=r'F:\Daodao\_chk'
AX=[0.7326,0.7292,0.7197,0.7378,0.7108,0.7278,0.6452,0.7532,0.7143,0.7537,0.7580,0.8482,0.6893,0.7536]
AY=[0.5400,0.5601,0.5391,0.5255,0.5092,0.5242,0.5195,0.5349,0.5455,0.5157,0.5352,0.5455,0.5509,0.5349]
AX[1]=0.39; AY[1]=0.44; AX[2]=0.55; AY[2]=0.365; AX[8]=0.69; AY[8]=0.525; AX[10]=0.46; AY[10]=0.425
IDS=['sword','brush','fan','ruler','scissors','nail','samehada','kubikiribocho','nuibari','kabutowari','shibuki','hiramekarei','kiba','haotianchui','kusabimaru','mortal_blade','open_gate','qianjisan','master_sword']
GX=[0.79,0.24,0.375,0.20,0.50,0.53,0.20,0.29,0.73,0.77,0.75,0.50,0.66,0.73,0.70,0.24,0.16,0.84,0.15]
GY=[0.19,0.17,0.65,0.28,0.75,0.55,0.25,0.69,0.21,0.24,0.20,0.90,0.88,0.60,0.27,0.76,0.29,0.18,0.79]
ROT=[-53,30,-15,50,-150,-30,35,113,-57,-56,-56,170,170,-125,-57,193,44,-55,124]
def wpfile(id): return os.path.join(SBASE,('single_hira.png' if id=='hiramekarei' else 'single_kiba.png')) if id in ('hiramekarei','kiba') else os.path.join(WBASE,f'weapon_{id}.png')
wimgs=[Image.open(wpfile(id)).convert('RGBA') for id in IDS]
def render(sp, wi, H=420, bg=(228,228,228)):
    face=Image.open(os.path.join(BASE,f'face_{sp}.png')).convert('RGBA')
    fh=H; fw=int(face.width*H/face.height); face=face.resize((fw,fh),Image.LANCZOS)
    canvas=Image.new('RGBA',(int(fw*2.0),int(fh*1.25)),bg+(255,)); ox=int(fw*0.5); oy=int(fh*0.08)
    canvas.alpha_composite(face,(ox,oy))
    w=wimgs[wi]; wh=int(fh*0.40); ww=int(wh*w.width/w.height); w=w.resize((ww,wh),Image.LANCZOS)
    rot=ROT[wi]; r=w.rotate(-rot,resample=Image.BICUBIC,expand=True)
    gx=GX[wi]*ww; gy=GY[wi]*wh; cx=ww/2; cy=wh/2; th=math.radians(rot); dx=gx-cx; dy=gy-cy
    rgx=r.width/2 + dx*math.cos(th)-dy*math.sin(th); rgy=r.height/2 + dx*math.sin(th)+dy*math.cos(th)
    px=ox+AX[sp]*fw; py=oy+AY[sp]*fh
    canvas.alpha_composite(r,(int(px-rgx),int(py-rgy)))
    return canvas.convert('RGB')
def sheet(sp):
    cells=[render(sp,i).resize((180,180),Image.LANCZOS) for i in range(19)]
    out=Image.new('RGB',(950,760),(255,255,255)); d=ImageDraw.Draw(out)
    for i,c in enumerate(cells):
        x=(i%5)*190+5; y=(i//5)*190+12; out.paste(c,(x,y))
        d.rectangle((x,y-12,x+180,y-1),fill=(0,0,0)); d.text((x+2,y-11),IDS[i],fill=(255,255,0))
    out.save(rf'F:\Daodao\_chk\pose3_sp{sp}.png'); print('saved',sp)
for sp in (0,10,8): sheet(sp)
