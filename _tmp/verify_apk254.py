# -*- coding: utf-8 -*-
import zipfile, re, hashlib, os
src = open(r'F:\Daodao\src\_apk\assets\dao.html', 'rb').read()
z = zipfile.ZipFile(r'F:\Daodao\道.apk')
b = z.read('assets/dao.html')
print('apk dao.html md5', hashlib.md5(b).hexdigest(), 'src md5', hashlib.md5(src).hexdigest(), 'same', b == src)
t = b.decode('utf-8', 'replace')
print('HTML_VER', re.search(r"HTML_VER='(\d+)'", t).group(1))
print('WPN_AX', re.search(r'var WPN_AX[^\n]*', t).group(0))
# manifest binary, look for version strings
mf = z.read('AndroidManifest.xml')
print('manifest has 254 codepoint?', b'254' in mf, len(mf))
print('apk size', os.path.getsize(r'F:\Daodao\道.apk'), 'exe size', os.path.getsize(r'F:\Daodao\道.exe'))
