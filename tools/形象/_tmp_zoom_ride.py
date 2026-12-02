# -*- coding: utf-8 -*-
from PIL import Image

files = [('selfcheck_mount_2.png', 'horse'), ('selfcheck_mount_4.png', 'deer'),
         ('selfcheck_mount_1.png', 'cloud'), ('selfcheck_mount_5.png', 'crane')]
for f, tag in files:
    im = Image.open(r'F:\Daodao\\' + f).convert('RGBA')
    bb = im.split()[3].getbbox()
    crop = im.crop(bb)
    z = crop.resize((crop.width * 3, crop.height * 3), Image.LANCZOS)
    bg = Image.new('RGBA', z.size, (16, 20, 38, 255))
    bg.alpha_composite(z)
    bg.convert('RGB').save(r'F:\Daodao\_bak\zoom_' + tag + '.png')
    print(tag, crop.size, '->', z.size)
