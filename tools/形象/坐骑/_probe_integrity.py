import os, sys
from PIL import Image
B = 'F:/Daodao/src/桌面分身/_bundle'
bad = []
empty = []
n = 0
for f in sorted(os.listdir(B)):
    p = os.path.join(B, f)
    if not os.path.isfile(p): continue
    if f.lower().endswith(('.png', '.jpg', '.jpeg')):
        n += 1
        if os.path.getsize(p) == 0:
            empty.append(f); continue
        try:
            im = Image.open(p); im.load()
        except Exception as e:
            bad.append((f, str(e)))
print('images=', n, 'empty=', len(empty), 'bad=', len(bad))
for f in empty: print('EMPTY', f)
for f, e in bad: print('BAD', f, e)
# six ridef10 coverage
for f in ['ridef_10.png','ridefc10.png','ridefh10.png','ridefs10.png','ridefd10.png','ridefp10.png']:
    p = os.path.join(B, f)
    im = Image.open(p).convert('RGBA')
    a = im.getchannel('A')
    px = list(a.getdata())
    op = sum(1 for v in px if v >= 200)
    print(f, im.size, 'opaque=%.1f%%' % (100*op/len(px)))
