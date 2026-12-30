# -*- coding: utf-8 -*-
import zipfile, re
z = zipfile.ZipFile(r'F:\Daodao\道.apk')
b = z.read('assets/dao.html').decode('utf-8', 'replace')
m = re.search(r"HTML_VER='(\d+)'", b)
print('apk dao.html HTML_VER =', m.group(1) if m else None, 'len', len(b))
t = open(r'F:\Daodao\道-随身版.html', encoding='utf-8', errors='replace').read()
m2 = re.search(r"HTML_VER='(\d+)'", t)
print('随身版 HTML_VER =', m2.group(1) if m2 else None)
