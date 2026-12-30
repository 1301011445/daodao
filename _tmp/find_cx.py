# -*- coding: utf-8 -*-
import io, re
t = io.open(r'F:\Daodao\src\_apk\assets\dao.html', encoding='utf-8', errors='replace').read()
for m in re.finditer(r'translate\(CX', t):
    print(t[m.start()-200:m.start()+80].replace('\n', ' | '))
    print('----')
