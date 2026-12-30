# -*- coding: utf-8 -*-
import io, re
t = io.open(r'F:\Daodao\src\_apk\assets\dao.html', encoding='utf-8', errors='replace').read()
for m in re.finditer(r'min-width\s*:\s*[^;]+;', t):
    s = max(0, m.start() - 60)
    print(repr(t[s:m.end() + 5]))
print('--- viewport meta')
i = t.find('name="viewport"')
print(repr(t[i - 60:i + 160]))
print('--- body/ html css')
for key in ['body {', 'html, body', '.stage', '#app', '#stage']:
    j = t.find(key)
    if j >= 0:
        print(key, '->', repr(t[j:j + 260]))
