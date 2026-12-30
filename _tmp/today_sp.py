# -*- coding: utf-8 -*-
import io, re
t = io.open(r'F:\Daodao\src\_apk\assets\dao.html', encoding='utf-8').read()
for m in re.finditer(r'TODAY_SP', t):
    print(t[max(0, m.start() - 80):m.start() + 120].replace('\n', ' '))
    print('---')
