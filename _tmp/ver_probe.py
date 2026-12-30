# -*- coding: utf-8 -*-
import io, re, hashlib, os
for p in [r'F:\Daodao\src\_apk\assets\dao.html', r'F:\Daodao\道-随身版.html']:
    b = open(p, 'rb').read()
    print(os.path.basename(os.path.dirname(p)), os.path.basename(p), len(b), hashlib.md5(b).hexdigest())
t = io.open(r'F:\Daodao\src\_apk\assets\dao.html', encoding='utf-8').read()
i = t.find('HTML_VER')
print(repr(t[max(0, i - 120):i + 160]))
for m in re.finditer(r"HTML_VER\s*=", t):
    print(m.start(), t[m.start() - 40:m.start() + 60].replace('\n', ' '))
