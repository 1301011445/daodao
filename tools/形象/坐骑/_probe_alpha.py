from PIL import Image
import os
D = 'F:/Daodao/src/桌面分身/_bundle'
files = ['ridef_10.png','ridefc10.png','ridefh10.png','ridefs10.png','ridefd10.png','ridefp10.png']
for f in files:
    p=os.path.join(D,f)
    if not os.path.exists(p):
        print(f,'MISSING'); continue
    im=Image.open(p)
    has=im.mode in ('RGBA','LA')
    ainfo=''
    if has:
        a=im.getchannel('A'); lo=sum(1 for v in a.getdata() if v<10)
        ainfo='transparent=%d'%lo
    rgb=im.convert('RGB'); w,h=rgb.size
    white=sum(1 for r,g,b in rgb.getdata() if r>245 and g>245 and b>245)
    print(f, im.mode, im.size, ainfo, 'white=%.1f%%'%(100*white/(w*h)))
