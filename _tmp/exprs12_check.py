# -*- coding: utf-8 -*-
import io, re, base64, os, json
from PIL import Image
import numpy as np
t = io.open(r'F:\Daodao\src\_apk\assets\dao.html', encoding='utf-8', errors='replace').read()
i = t.find('var EXPRS')
j = t.find('[', i)
depth = 0; k = j; instr = False; q = ''
while k < len(t):
    c = t[k]
    if instr:
        if c == q: instr = False
        k += 1; continue
    if c in '"\'': instr = True; q = c
    elif c == '[': depth += 1
    elif c == ']':
        depth -= 1
        if depth == 0: break
    k += 1
seg = t[j:k + 1]
print('seg len', len(seg), 'head', repr(seg[:60]), 'tail', repr(seg[-60:]))
try:
    arr = json.loads(seg)
except Exception as e:
    print('json fail', e)
    # fallback: strip trailing commas
    seg2 = re.sub(r',\s*([\]])', r'\1', seg)
    arr = json.loads(seg2)
print('rows', len(arr), [len(r) for r in arr])
out = r'F:\Daodao\_tmp\sp12_probe\exprs12'
os.makedirs(out, exist_ok=True)
row = arr[12]
for m, uri in enumerate(row):
    b64 = uri.split('base64,', 1)[1]
    d = base64.b64decode(b64)
    fn = os.path.join(out, 'EXPRS_12_%d.webp' % m)
    open(fn, 'wb').write(d)
    im = Image.open(fn).convert('RGBA')
    a = np.array(im).astype(int)
    rgb = a[:, :, :3]; al = a[:, :, 3]
    mn = rgb.min(axis=2); mx = rgb.max(axis=2)
    wm = (al > 20) & (mn >= 228) & ((mx - mn) <= 16)
    h = a.shape[0]
    ys, xs = np.where(al > 20)
    print('EXPRS[12][%d]' % m, im.size, 'whiteish bottom', int(wm[int(h * 0.85):].sum()), 'bbox', xs.min(), ys.min(), xs.max(), ys.max())
