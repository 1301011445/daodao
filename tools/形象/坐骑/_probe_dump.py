from PIL import Image
import os, glob
D = 'F:/Daodao'
for f in ['_ride_mv00.png','_ride_idle00.png']:
    p = os.path.join(D, f)
    im = Image.open(p).convert('RGBA')
    w,h = im.size
    px = list(im.getdata())
    op = sum(1 for r,g,b,a in px if a>=200)
    ow = sum(1 for r,g,b,a in px if a>=200 and r>245 and g>245 and b>245)
    print(f, im.size, 'opaque=%d'%(op), 'opaque_white=%.1f%%'%(100*ow/op if op else 0))
# dark contact sheet of 4 idle + 4 mv
names = ['_ride_mv00.png','_ride_mv03.png','_ride_mv06.png','_ride_idle00.png','_ride_idle02.png']
h=260; res=[]
for n in names:
    im=Image.open(os.path.join(D,n)).convert('RGBA')
    res.append(im.resize((int(im.width*h/im.height),h), Image.LANCZOS))
W=sum(r.width for r in res)+10*(len(res)+1)
sheet=Image.new('RGB',(W,h+24),(32,34,38)); x=10
for r in res:
    sheet.paste(r,(x,22),r); x+=r.width+10
sheet.save('F:/Daodao/_dump_sheet.png')
print('sheet', sheet.size)
