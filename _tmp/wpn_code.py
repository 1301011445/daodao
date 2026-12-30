# -*- coding: utf-8 -*-
import io, re
t = io.open(r'F:\Daodao\src\_apk\assets\dao.html', encoding='utf-8', errors='replace').read()
i = t.find('WPN_AX[')
print(t[i - 2200:i + 2600])
