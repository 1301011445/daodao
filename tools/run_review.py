# -*- coding: utf-8 -*-
import subprocess, sys, os
p = r'F:\Daodao\tools\形象\评审表A1_A10.py'
d = os.path.dirname(p)
r = subprocess.run([sys.executable, p], cwd=d, capture_output=True, text=True, encoding='utf-8', errors='replace')
print('=== 形象评审表 A1-A10 ===')
print('RC=%d' % r.returncode)
print(r.stdout[-6000:])
print('=== STDERR ===')
print((r.stderr or '')[-1500:])
