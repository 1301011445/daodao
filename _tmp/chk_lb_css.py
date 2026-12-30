# -*- coding: utf-8 -*-
import io
t = io.open(r'F:\Daodao\src\_apk\assets\dao.html', encoding='utf-8', errors='replace').read()
i = t.find('#bar .minis button .lb')
print(repr(t[i:i + 420]))
