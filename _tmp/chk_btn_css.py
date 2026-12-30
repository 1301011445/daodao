# -*- coding: utf-8 -*-
import io
t = io.open(r'F:\Daodao\src\_apk\assets\dao.html', encoding='utf-8', errors='replace').read()
i = t.find('.minis')
print('minis idx', i)
print(repr(t[i - 400:i + 900]))
j = t.find('button{')
if j < 0:
    j = t.find('button {')
print('base button idx', j)
print(repr(t[j:j + 400]) if j >= 0 else 'none')
