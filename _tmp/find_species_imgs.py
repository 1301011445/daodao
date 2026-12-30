# -*- coding: utf-8 -*-
import io, re
t = io.open(r'F:\Daodao\src\_apk\assets\dao.html', encoding='utf-8', errors='replace').read()
# find variable declarations containing data:image
for m in re.finditer(r'(?:var|let|const)\s+([A-Za-z_$][\w$]*)\s*=\s*\[', t):
    seg = t[m.end():m.end() + 200]
    if 'data:image' in seg:
        print('VAR', m.group(1), 'at', m.start())
# print a slice around FACES start
i = t.find('var FACES')
print(repr(t[i:i + 260]))
# count items inside FACES[...]
j = t.find('[', i)
k = t.find('data:image', j)
print('second image offset', k - j)
