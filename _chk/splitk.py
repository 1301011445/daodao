from PIL import Image
import math, os, numpy as np
WBASE=r'F:\Daodao\武器系统\素材'; OUT=r'F:\Daodao\_chk'
im=Image.open(os.path.join(WBASE,'weapon_kiba.png')).convert('RGBA'); W,H=im.size; cx,cy=W/2,H/2
angle=-41.0; th=math.radians(angle); r=im.rotate(angle,resample=Image.BICUBIC,expand=True); ncx,ncy=r.width/2,r.height/2
def tr(p):
    dx,dy=p[0]*W-cx,p[1]*H-cy; return (math.cos(th)*dx+math.sin(th)*dy+ncx,-math.sin(th)*dx+math.cos(th)*dy+ncy)
hx,hy=tr((0.86,0.86)); tx,ty=tr((0.17,0.07)); ccx=(hx+tx)/2; stripw=520
crop=r.crop((max(0,int(ccx-stripw/2)),max(0,int(min(hy,ty))-40),min(r.width,int(ccx+stripw/2)),min(r.height,int(max(hy,ty))+40)))
a=np.array(crop); alpha=a[:,:,3]; L=np.full(alpha.shape[0],-1); R=np.full(alpha.shape[0],-1)
for y in range(alpha.shape[0]):
    xs=np.where(alpha[y]>20)[0]
    if len(xs): L[y]=xs[0]; R[y]=xs[-1]
valid=np.where(L>=0)[0]; width=R-L+1; h=alpha.shape[0]
band=[int(y) for y in valid if 0.30*h<=y<=0.67*h]; med=float(np.median(width[band][width[band]>40]))
bad=[int(y) for y in band if width[y] > med*1.15+10]
print('median',med,'bad',len(bad),'range',min(bad),max(bad))
badset=set()
for y in bad:
    for d in range(-25,26):
        yy=y+d
        if 0.30*h<=yy<=0.67*h: badset.add(yy)
good=[int(y) for y in valid if y not in badset]
for y in sorted(badset):
    prev=[g for g in good if g<y]; nxt=[g for g in good if g>y]
    gp,gn=prev[-1],nxt[0]; t=(y-gp)/(gn-gp); l=int(L[gp]*(1-t)+L[gn]*t); rr=int(R[gp]*(1-t)+R[gn]*t)
    alpha[y,:max(0,l)]=0; alpha[y,min(alpha.shape[1],rr+1):]=0
a[:,:,3]=alpha; res=Image.fromarray(a,'RGBA'); res=res.crop(res.getbbox()); res.save(os.path.join(OUT,'single_kiba.png'))
bg=Image.new('RGB',(res.width+40,res.height+40),(220,220,220)); bg.paste(res,(20,20),res); bg.save(os.path.join(OUT,'single_kiba_bg.png')); print('final',res.size)
