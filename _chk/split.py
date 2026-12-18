from PIL import Image, ImageDraw
import math, os
WBASE=r'F:\Daodao\武器系统\素材'; OUT=r'F:\Daodao\_chk'
def single(name, hilt, tip, stripw, angle_deg, out):
    im=Image.open(os.path.join(WBASE,f'weapon_{name}.png')).convert('RGBA')
    W,H=im.size; cx,cy=W/2,H/2
    th=math.radians(angle_deg)
    r=im.rotate(angle_deg,resample=Image.BICUBIC,expand=True)
    ncx,ncy=r.width/2,r.height/2
    def tr(p):
        dx,dy=p[0]-cx,p[1]-cy
        return (math.cos(th)*dx+math.sin(th)*dy+ncx, -math.sin(th)*dx+math.cos(th)*dy+ncy)
    hx,hy=tr((hilt[0]*W,hilt[1]*H)); tx,ty=tr((tip[0]*W,tip[1]*H))
    x0=int(min(hx,tx)-stripw/2); x1=int(max(hx,tx)+stripw/2)
    y0=int(min(hy,ty)); y1=int(max(hy,ty))
    # widen x around centerline
    ccx=(hx+tx)/2; x0=int(ccx-stripw/2); x1=int(ccx+stripw/2)
    crop=r.crop((max(0,x0),max(0,y0-10),min(r.width,x1),min(r.height,y1+10)))
    crop.save(os.path.join(OUT,out)); print(name,'rot',r.size,'hilt',hx,hy,'tip',tx,ty,'crop',crop.size)
    # preview on gray
    bg=Image.new('RGB',(crop.width+40,crop.height+40),(220,220,220)); bg.paste(crop,(20,20),crop); bg.save(os.path.join(OUT,out.replace('.png','_bg.png')))
single('hiramekarei',(0.14,0.86),(0.82,0.09),300,41.4,'single_hira.png')
single('kiba',(0.12,0.86),(0.80,0.10),200,40.0,'single_kiba.png')
