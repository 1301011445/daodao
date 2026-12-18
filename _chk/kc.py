from PIL import Image
im=Image.open(r'F:\Daodao\武器系统\素材\weapon_kiba.png').convert('RGBA')
W,H=im.size
c=im.crop((int(W*.32),int(H*.35),int(W*.68),int(H*.65))).convert('RGB')
c=c.resize((c.width*2,c.height*2),Image.LANCZOS)
c.save(r'F:\Daodao\_chk\kiba_cross.png'); print(c.size)
