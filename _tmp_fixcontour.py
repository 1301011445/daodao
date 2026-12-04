# -*- coding: utf-8 -*-
import io
files = [r'F:\Daodao\tools\音乐\打工人歌\积极歌_v26.py',
         r'F:\Daodao\tools\音乐\打工人歌\打工人歌.py',
         r'F:\Daodao\tools\音乐\少年歌\少年歌.py']
old = '[2, 4, 5, 4, 2, 0, 5, 0]'
new = '[2, 4, 6, 7, 6, 4, 2, 0]'
for f in files:
    t = io.open(f, encoding='utf-8').read()
    c = t.count(old)
    t = t.replace(old, new)
    io.open(f, 'w', encoding='utf-8', newline='').write(t)
    print(f, 'replaced', c)
