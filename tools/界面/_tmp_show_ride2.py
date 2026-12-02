# -*- coding: utf-8 -*-
import io
s = io.open(r'F:\Daodao\src\_apk\assets\dao.html', encoding='utf-8', errors='ignore').read()
for key in ['rideImg(', 'rh = mh * 0.72', 'mountState > 0']:
    k = s.find(key)
    print('###', key, k)
k = s.find('0.72')
print(s[max(0, k - 1500):k + 900])
