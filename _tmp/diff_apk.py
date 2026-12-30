# -*- coding: utf-8 -*-
import zipfile
old = zipfile.ZipFile(r'F:\Daodao\道.apk')
new = zipfile.ZipFile(r'F:\Daodao\src\_apk\Dao.apk')
on = {i.filename: i.compress_size for i in old.infolist()}
nn = {i.filename: i.compress_size for i in new.infolist()}
added = sorted(set(nn) - set(on), key=lambda k: -nn[k])
removed = sorted(set(on) - set(nn))
changed = sorted([k for k in set(on) & set(nn) if on[k] != nn[k]], key=lambda k: -(nn[k] - on[k]))
print('added', len(added), sum(nn[k] for k in added))
for k in added[:20]:
    print('  +', k, nn[k])
print('removed', len(removed), sum(on[k] for k in removed))
for k in removed[:10]:
    print('  -', k, on[k])
print('changed', len(changed))
for k in changed[:10]:
    print('  ~', k, on[k], '->', nn[k])
print('old total', sum(on.values()), 'new total', sum(nn.values()))
