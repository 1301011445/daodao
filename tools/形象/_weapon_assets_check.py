from PIL import Image
import glob, os
for p in sorted(glob.glob(r'F:\Daodao\武器系统\素材\weapon_*.png')):
    im = Image.open(p).convert('RGBA')
    a = im.getchannel('A').getextrema()
    print(os.path.basename(p), 'alpha_range=', a, 'corner=', im.getpixel((4,4)))
