# -*- coding: utf-8 -*-
from PIL import Image
A = r'F:\Daodao\src\_apk\assets'
for n in ['cloud', 'horse', 'sword', 'deer', 'crane', 'unicorn']:
    im = Image.open(A + '\\mount_' + n + '.png').convert('RGBA')
    a = im.split()[3]
    W, H = im.size
    rows = []
    for y in range(H):
        cnt = sum(1 for x in range(0, W, 2) if a.getpixel((x, y)) > 60)
        rows.append(cnt)
    mx = max(rows) or 1
    ymax = rows.index(mx)
    y60 = next((y for y in range(H) if rows[y] >= 0.60 * mx), None)
    y80 = next((y for y in range(H) if rows[y] >= 0.80 * mx), None)
    print(f'{n:8s} {W}x{H} maxrow={ymax}({ymax/H:.3f}) y60={y60}({(y60 or 0)/H:.3f}) y80={y80}({(y80 or 0)/H:.3f})')
