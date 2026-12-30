# -*- coding: utf-8 -*-
import io, re
pages = [
    r'F:\Daodao\引导页_src\index.html',
    r'C:\Users\LDY\Doubao\chats\2026-11-11\new-chat\道落地页\道_落地页_v069.html',
    r'F:\Daodao\版本清单_src\index.html',
    r'C:\Users\LDY\Doubao\chats\2026-11-11\new-chat\vermanifest\index.html',
]
for p in pages:
    s = io.open(p, encoding='utf-8', newline='').read()
    print('=====', p, len(s))
    for pat in [r'data-ver="[^"]*"', r'data-exe="[^"]*"', r'data-apk="[^"]*"', r'data-bytes="[^"]*"']:
        print('  ', re.findall(pat, s)[:6])
    hits = re.findall(r'[^\n]{0,40}2\.53[^\n]{0,60}', s)
    for h in hits[:6]:
        print('   ..', h.strip()[:180])
    print('  count 253:', s.count('253'), 'count 2.53:', s.count('2.53'), 'count 44.3:', s.count('44.3'), 'count 59.3:', s.count('59.3'))
