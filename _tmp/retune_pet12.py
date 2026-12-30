# -*- coding: utf-8 -*-
"""把桌面端 sp12 武器锚点从 0.6643/0.4844 调到按像素量出来的掌心 (185.2,254.0)/280x481。"""
import io
p = r'F:\Daodao\src\桌面分身\pet.cs'
s = io.open(p, encoding='utf-8', newline='').read()
assert s.count('0.6643f') == 1 and s.count('0.4844f') == 1
s = s.replace('0.6643f', '0.6614f').replace('0.4844f', '0.5281f')
io.open(p, 'w', encoding='utf-8', newline='').write(s)
print('pet.cs anchor -> 0.6614f / 0.5281f')
