# -*- coding: utf-8 -*-
"""2026-12-30 v254 发版：三页 + 本地清单副本 升到 254 / 新短链 / 新字节数。"""
import io, os, shutil, re

NEW_VER = '254'
EXE_URL = 'https://aka.doubaocdn.com/s/JHBumbh9kY'
APK_URL = 'https://aka.doubaocdn.com/s/PUd86Tcb9X'
EXE_LEN = '46369792'
APK_LEN = '65131900'
OLD_EXE = 'https://aka.doubaocdn.com/s/DnvFWorXYw'
OLD_APK = 'https://aka.doubaocdn.com/s/0YslSuYmuX'
NOTE = ('<p>本次更新：2.54——白衫少年（12号）立绘换清：脚底大片白底、腿间白条、肩头白角都去掉了；'
        '长剑握点按真实手位重标，剑柄贴合手心（手机端、电脑端同步）；'
        '补齐安装包里此前没跟上的走路/表情素材，并修正安装包版本号（此前几版包里写的还是 2.52）；更新于 2026-12-30。</p>')


def patch(path, pairs, must=True):
    s = io.open(path, encoding='utf-8', newline='').read()
    raw = s
    for old, new, cnt in pairs:
        n = s.count(old)
        if must:
            assert n == cnt, (path, old[:50], n, cnt)
        s = s.replace(old, new)
    if s != raw:
        shutil.copy2(path, path + '.bak_20261230_v254')
        io.open(path, 'w', encoding='utf-8', newline='').write(s)
    print('OK', path, 'changed=', s != raw)


common = [
    ('data-ver="253"', 'data-ver="%s"' % NEW_VER, 1),
    ('data-exe="%s"' % OLD_EXE, 'data-exe="%s"' % EXE_URL, 1),
    ('data-apk="%s"' % OLD_APK, 'data-apk="%s"' % APK_URL, 1),
    ('data-bytes="46369792"', 'data-bytes="%s"' % EXE_LEN, 1),
    ('data-bytes="62213436"', 'data-bytes="%s"' % APK_LEN, 1),
    ('v2.53', 'v2.54', 2),
    ('59.3 MB', '62.1 MB', 1),
    ('版本 2.53 · 2026-12-30', '版本 2.54 · 2026-12-30', 1),
]

P1 = r'F:\Daodao\引导页_src\index.html'
P2 = r'C:\Users\LDY\Doubao\chats\2026-11-11\new-chat\道落地页\道_落地页_v069.html'
P3 = r'F:\Daodao\版本清单_src\index.html'
P4 = r'C:\Users\LDY\Doubao\chats\2026-11-11\new-chat\vermanifest\index.html'

patch(P1, common)
patch(P2, common)
for p in [P3, P4]:
    s = io.open(p, encoding='utf-8', newline='').read()
    # 在第一条“本次更新”前插入 2.54
    m = re.search(r'<p>本次更新：2\.53', s)
    assert m, p
    pairs = [
        ('data-ver="253"', 'data-ver="%s"' % NEW_VER, 1),
        ('data-exe="%s"' % OLD_EXE, 'data-exe="%s"' % EXE_URL, 1),
        ('data-apk="%s"' % OLD_APK, 'data-apk="%s"' % APK_URL, 1),
        ('<p>本次更新：2.53', NOTE + '\n<p>本次更新：2.53', 1),
    ]
    if '当前版本号：253' in s:
        pairs.append(('当前版本号：253（电脑 46369792 字节，手机 62213436 字节）',
                      '当前版本号：254（电脑 %s 字节，手机 %s 字节）' % (EXE_LEN, APK_LEN), 1))
    if '59.3 MB' in s:
        pairs.append(('59.3 MB', '62.1 MB', 1))
    patch(p, pairs, must=False)
