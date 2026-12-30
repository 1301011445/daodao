# -*- coding: utf-8 -*-
import io, re, base64
t = io.open(r'F:\Daodao\src\_apk\assets\dao.html', encoding='utf-8', errors='replace').read()
i = t.find("wpnImg.src = 'data:image/png;base64,")
j = t.find("'", i + 20)
b64 = t[i + len("wpnImg.src = 'data:image/png;base64,"):j]
data = base64.b64decode(b64)
open(r'F:\Daodao\_tmp\sp12_probe\weapon_sword.png', 'wb').write(data)
from PIL import Image
im = Image.open(io.BytesIO(data))
print('weapon', im.size, im.mode, len(data), 'b64len', len(b64))
# context around wpn drawing to confirm CX/CY
k = t.find('var CW = 260')
print(t[k:k+300])
