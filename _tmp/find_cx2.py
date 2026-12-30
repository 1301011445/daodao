# -*- coding: utf-8 -*-
import io, re
t = io.open(r'F:\Daodao\src\_apk\assets\dao.html', encoding='utf-8', errors='replace').read()
for m in re.finditer(r'\bCX\b', t):
    s = t[max(0, m.start() - 70):m.start() + 70].replace('\n', ' | ')
    print(s)
    print('----')
