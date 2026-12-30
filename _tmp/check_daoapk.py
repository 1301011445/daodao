# -*- coding: utf-8 -*-
import zipfile, shutil, subprocess, os, re, hashlib
src = r'F:\Daodao\src\_apk\Dao.apk'
tmp = r'F:\Daodao\_tmp\dao_chk.apk'
shutil.copy2(src, tmp)
aapt = r'E:\AndroidTools\sdk\build-tools\34.0.0\aapt.exe'
out = subprocess.run([aapt, 'dump', 'badging', tmp], capture_output=True)
txt = out.stdout.decode('utf-8', 'replace')
for line in txt.splitlines():
    if 'versionCode' in line:
        print(line)
z = zipfile.ZipFile(src)
h = hashlib.md5(z.read('assets/dao.html')).hexdigest()
print('apk dao md5', h, 'HTML_VER', re.search(r"HTML_VER='(\d+)'", z.read('assets/dao.html').decode('utf-8', 'replace')).group(1))
print('size', os.path.getsize(src))
os.remove(tmp)
