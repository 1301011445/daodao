# -*- coding: utf-8 -*-
"""2026-12-31 v254 收尾：三页 + 本地清单副本的 exe 直链换成 12-30 23:01 重编的新锚点 exe（同字节数 46369792）。"""
import io, shutil

OLD = 'https://aka.doubaocdn.com/s/JHBumbh9kY'
NEW = 'https://aka.doubaocdn.com/s/gzWbDbijWH'
OLD_NOTE = '剑柄贴合手心（手机端、电脑端同步）'
NEW_NOTE = '剑柄贴合手心（手机端、电脑端同步；电脑端安装包 12-31 已换为修正版）'

P = [
    r'F:\Daodao\引导页_src\index.html',
    r'C:\Users\LDY\Doubao\chats\2026-11-11\new-chat\道落地页\道_落地页_v069.html',
    r'F:\Daodao\版本清单_src\index.html',
    r'C:\Users\LDY\Doubao\chats\2026-11-11\new-chat\vermanifest\index.html',
]

for path in P:
    s = io.open(path, encoding='utf-8', newline='').read()
    raw = s
    assert s.count(OLD) == 1, (path, 'data-exe old count', s.count(OLD))
    s = s.replace(OLD, NEW)
    if OLD_NOTE in s:
        s = s.replace(OLD_NOTE, NEW_NOTE)
    if s != raw:
        shutil.copy2(path, path + '.bak_20261231_v254b')
        io.open(path, 'w', encoding='utf-8', newline='').write(s)
    print('OK', path, 'changed=', s != raw, 'new=', s.count(NEW))
