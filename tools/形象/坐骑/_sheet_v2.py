from PIL import Image, ImageDraw
import os
B = 'F:/Daodao/src/桌面分身/_bundle'
jobs = [('ridef_10.png','独角兽'),('ridefc10.png','祥云'),('ridefh10.png','木马'),('ridefs10.png','飞剑'),('ridefd10.png','小鹿'),('ridefp10.png','纸鹤')]
h=300; res=[]
for f,nm in jobs:
    im=Image.open(os.path.join(B,f)).convert('RGBA')
    res.append((nm, im.resize((int(im.width*h/im.height), h), Image.LANCZOS)))
W=sum(r.width for _,r in res)+10*(len(res)+1)
sheet=Image.new('RGB',(W,h+26),(32,34,38)); d=ImageDraw.Draw(sheet); x=10
for nm,r in res:
    sheet.paste(r,(x,22),r); d.text((x+4,4),nm,fill=(255,230,120)); x+=r.width+10
sheet.save('F:/Daodao/_ridef10_sheet_v2.png')
print('ok', sheet.size)
