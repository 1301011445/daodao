from PIL import Image
import os
D = 'F:/Daodao/src/桌面分身/_bundle'
files = ['ridef_8.png','ridef_10.png','ridefc10.png','ridefh10.png','ridefs10.png','ridefd10.png','ridefp10.png']
for f in files:
    p=os.path.join(D,f)
    if not os.path.exists(p):
        print(f,'MISSING'); continue
    im=Image.open(p).convert('RGBA'); w,h=im.size
    px=im.getdata()
    op_white=0; opaque=0
    for r,g,b,a in px:
        if a>=200: opaque+=1
        if a>=200 and r>245 and g>245 and b>245: op_white+=1
    print(f, im.size, 'opaque_white=%.1f%%'%(100*op_white/opaque) if opaque else 'na')
