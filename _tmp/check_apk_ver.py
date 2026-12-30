# -*- coding: utf-8 -*-
import zipfile, shutil, subprocess, os
mf = zipfile.ZipFile(r'F:\Daodao\道.apk').read('AndroidManifest.xml')
for pat in [b'2.54', '2.54'.encode('utf-16-le'), b'2.53', '2.53'.encode('utf-16-le')]:
    print(repr(pat), mf.count(pat))
aapt = r'E:\AndroidTools\sdk\build-tools\34.0.0\aapt.exe'
print('aapt exists', os.path.exists(aapt))
if os.path.exists(aapt):
    tmp = r'F:\Daodao\_tmp\dao_chk.apk'
    shutil.copy2(r'F:\Daodao\道.apk', tmp)
    out = subprocess.run([aapt, 'dump', 'badging', tmp], capture_output=True)
    txt = out.stdout.decode('utf-8', 'replace')
    for line in txt.splitlines():
        if 'versionCode' in line or 'package:' in line:
            print(line)
    print('rc', out.returncode, out.stderr.decode('utf-8', 'replace')[:200])
