# -*- coding: utf-8 -*-
import re, subprocess, sys, os
p = r'F:\Daodao\src\_apk\assets\dao.html'
s = open(p, encoding='utf-8').read()
blocks = re.findall(r'<script[^>]*>(.*?)</script>', s, re.S)
out = os.path.join(r'F:\Daodao\tools', '_tmp_dao_js.js')
open(out, 'w', encoding='utf-8').write('\n;\n'.join(blocks))
print('blocks=%d chars=%d' % (len(blocks), sum(len(b) for b in blocks)))
r = subprocess.run(['node', '--check', out], capture_output=True, text=True)
print('node_check rc=', r.returncode)
print((r.stdout + r.stderr)[:400])
