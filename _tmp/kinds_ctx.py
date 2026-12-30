# -*- coding: utf-8 -*-
import io
t = io.open(r'F:\Daodao\src\_apk\assets\dao.html', encoding='utf-8').read()
i = t.find("= [12, 13, 6, 7, 8, 11,")
print(t[i - 400:i + 400])
