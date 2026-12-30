# -*- coding: utf-8 -*-
# 2026-12-30 v253 发版：把三页（引导/下载页、版本清单页、落地页）的版本号、短链、字节数、日期对齐本地新包
import io, os, shutil, sys

NEW_VER = '253'
EXE_URL = 'https://aka.doubaocdn.com/s/DnvFWorXYw'
APK_URL = 'https://aka.doubaocdn.com/s/0YslSuYmuX'
EXE_LEN = '46369792'
APK_LEN = '62213436'
OLD_EXE = 'https://aka.doubaocdn.com/s/Mq2i6xy7JS'
OLD_APK = 'https://aka.doubaocdn.com/s/jEm4LydTE9'

def patch(path, pairs, must=True):
    s = io.open(path, encoding='utf-8', newline='').read()
    raw = s
    for old, new, cnt in pairs:
        n = s.count(old)
        if must:
            assert n == cnt, (path, old[:40], n, cnt)
        s = s.replace(old, new)
    if s != raw:
        shutil.copy2(path, path + '.bak_20261230_v253')
        io.open(path, 'w', encoding='utf-8', newline='').write(s)
    print('OK', path, 'changed=', s != raw)

common = [
    ('data-ver="252"', 'data-ver="%s"' % NEW_VER, 1),
    ('data-exe="%s"' % OLD_EXE, 'data-exe="%s"' % EXE_URL, 1),
    ('data-apk="%s"' % OLD_APK, 'data-apk="%s"' % APK_URL, 1),
    ('data-bytes="46435328"', 'data-bytes="%s"' % EXE_LEN, 1),
    ('data-bytes="62217496"', 'data-bytes="%s"' % APK_LEN, 1),
    ('v2.52', 'v2.53', 2),
    ('44.3 ', '44.2 ', 1),
    ('版本 2.52 · 2026-12-18', '版本 2.53 · 2026-12-30', 1),
]

P1 = r'F:\Daodao\引导页_src\index.html'
P2 = r'C:\Users\LDY\Doubao\chats\2026-11-11\new-chat\道落地页\道_落地页_v069.html'
P3 = r'F:\Daodao\版本清单_src\index.html'

patch(P1, common)
patch(P2, common)
patch(P3, [
    ('data-ver="252"', 'data-ver="%s"' % NEW_VER, 1),
    ('data-exe="%s"' % OLD_EXE, 'data-exe="%s"' % EXE_URL, 1),
    ('data-apk="%s"' % OLD_APK, 'data-apk="%s"' % APK_URL, 1),
    ('<p>本次更新：2.52——',
     '<p>本次更新：2.53——键盘也能用「道」了：Tab 能走到每个按钮、回车/空格能按，回车能开电脑端 IP 输入框，只念 ✓ × 的按钮补上了「完成待办 / 删除待办」名字；手机端跟着系统「减少动态效果」自动关动画；顺带去掉了白裙少女等立绘轮廓上的白边；更新于 2026-12-30。</p>\n<p>本次更新：2.52——', 1),
    ('<p>当前版本号：252（电脑 46435328 字节，手机 62217496 字节）</p>',
     '<p>当前版本号：253（电脑 %s 字节，手机 %s 字节）</p>' % (EXE_LEN, APK_LEN), 1),
])
