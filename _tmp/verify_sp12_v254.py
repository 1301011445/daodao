# -*- coding: utf-8 -*-
import io, re, os, hashlib, zipfile
p = r'F:\Daodao\src\_apk\assets\dao.html'
t = io.open(p, encoding='utf-8').read()
print('bytes', os.path.getsize(p), 'md5', hashlib.md5(open(p, 'rb').read()).hexdigest())
print(re.search(r'var WPN_AX[^\n]*', t).group(0))
print(re.search(r'var WPN_AY[^\n]*', t).group(0))
print(re.search(r"HTML_VER='\d+'", t).group(0))
print('随身版 same:', hashlib.md5(open(r'F:\Daodao\道-随身版.html', 'rb').read()).hexdigest())
for key in ['0.6893', '0.6464', '0.6643', '0.5405', '0.4844']:
    print(key, t.count(key))
pet = io.open(r'F:\Daodao\src\桌面分身\pet.cs', encoding='utf-8').read()
print('APP_VER', re.search(r'APP_VER = \d+', pet).group(0))
print('pet WPN_AX', re.search(r'float\[\] WPN_AX = \{[^}]+\}', pet).group(0))
print('pet WPN_AY', re.search(r'float\[\] WPN_AY = \{[^}]+\}', pet).group(0))
man = io.open(r'F:\Daodao\src\_apk\AndroidManifest.xml', encoding='utf-8').read()
print(re.search(r'versionCode="\d+"', man).group(0), re.search(r'versionName="[\d.]+"', man).group(0))
