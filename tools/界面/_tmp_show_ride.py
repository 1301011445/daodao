# -*- coding: utf-8 -*-
import io
s = io.open(r'F:\Daodao\src\_apk\assets\dao.html', encoding='utf-8', errors='ignore').read()
k = s.find('mountGeom')
print('mountGeom at', k)
print(s[max(0, k - 900):k + 1600])
