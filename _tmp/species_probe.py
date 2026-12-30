# -*- coding: utf-8 -*-
import io, re
t = io.open(r'F:\Daodao\src\_apk\assets\dao.html', encoding='utf-8').read()
i = t.find('var POSE_KINDS')
print(t[i:i + 200])
for m in list(re.finditer(r'\bspecies\s*=', t))[:12]:
    print('>', t[m.start() - 60:m.start() + 80].replace('\n', ' '))
print('DAY_NO def:')
i = t.find('var DAY_NO')
print(t[i - 100:i + 200])
