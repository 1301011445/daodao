from PIL import Image
import math, os, numpy as np
WBASE=r'F:\Daodao\武器系统\素材'; OUT=r'F:\Daodao\_chk'
def extract(name, hilt, tip, stripw, angle_deg, out):
    im=Image.open(os.path.join(WBASE,f'weapon_{name}.png')).convert('RGBA')
    W,H=im.size; cx,cy=W/2,H/2; th=math.radians(angle_deg)
    r=im.rotate(angle_deg,resample=Image.BICUBIC,expand=True)
    ncx,ncy=r.width/2,r.height/2
    def tr(p):
        dx,dy=p[0]*W-cx,p[1]*H-cy
        return (math.cos(th)*dx+math.sin(th)*dy+ncx, -math.sin(th)*dx+math.cos(th)*dy+ncy)
    hx,hy=tr(hilt); tx,ty=tr(tip); ccx=(hx+tx)/2
    crop=r.crop((max(0,int(ccx-stripw/2)),max(0,int(min(hy,ty))-10),min(r.width,int(ccx+stripw/2)),min(r.height,int(max(hy,ty))+10)))
    a=np.array(crop); alpha=a[:,:,3]
    L=np.full(alpha.shape[0],-1); R=np.full(alpha.shape[0],-1)
    for y in range(alpha.shape[0]):
        xs=np.where(alpha[y]>20)[0]
        if len(xs): L[y]=xs[0]; R[y]=xs[-1]
    valid=np.where(L>=0)[0]; width=R-L+1; med=float(np.median(width[valid][width[valid]>40]))
    print(name,'median width',med,'max',int(width[valid].max()))
    bad=[int(y) for y in valid if width[y] > med*1.18+12]
    badset=set()
    for y in bad:
        for d in range(-30,31):
            yy=y+d
            if 0<=yy<alpha.shape[0]: badset.add(yy)
    good=[int(y) for y in valid if y not in badset]
    for y in sorted(badset):
        prev=[g for g in good if g<y]; nxt=[g for g in good if g>y]
        if prev and nxt:
            gp,gn=prev[-1],nxt[0]; t=(y-gp)/(gn-gp); l=int(L[gp]*(1-t)+L[gn]*t); rr=int(R[gp]*(1-t)+R[gn]*t)
        elif prev: l,rr=int(L[prev[-1]]),int(R[prev[-1]])
        else: l,rr=int(L[nxt[0]]),int(R[nxt[0]])
        # keep only within a bit beyond interpolated edges
        alpha[y,:max(0,l)]=0; alpha[y,min(alpha.shape[1],rr+1):]=0
    a[:,:,3]=alpha; res=Image.fromarray(a,'RGBA'); res=res.crop(res.getbbox()); res.save(os.path.join(OUT,out))
    bg=Image.new('RGB',(res.width+40,res.height+40),(220,220,220)); bg.paste(res,(20,20),res); bg.save(os.path.join(OUT,out.replace('.png','_bg.png')))
    print(name,'bad',len(badset),'final',res.size)
extract('hiramekarei',(0.14,0.86),(0.82,0.08),320,41.4,'single_hira.png')
extract('kiba',(0.17,0.82),(0.80,0.07),360,40.0,'single_kiba.png')
