# -*- coding: utf-8 -*-
import io, re
t = io.open(r'F:\Daodao\src\_apk\assets\dao.html', encoding='utf-8', errors='replace').read()
for key in ['POSES_7', 'POSES_11', 'POSES[', 'FACES[', 'WPN_AY[', '_ks =']:
    idxs = [m.start() for m in re.finditer(re.escape(key), t)]
    print('===', key, len(idxs))
    for i in idxs[:6]:
        # skip declaration
        print('   ...', repr(t[i - 90:i + 120]).replace('\\n', ' '))
