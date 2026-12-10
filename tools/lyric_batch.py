# -*- coding: utf-8 -*-
import io, os, sys, importlib.util, glob
JUDGE = r'F:\Daodao\tools\音乐\歌词学习\歌词判据.py'
spec = importlib.util.spec_from_file_location('judge', JUDGE)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
files = []
for d in (r'F:\Daodao\曲库', r'F:\Daodao'):
    for p in glob.glob(os.path.join(d, '*词*.md')):
        files.append(p)
seen = []
for p in sorted(files):
    if os.path.basename(p) == os.path.basename(p) and p not in seen:
        seen.append(p)
print('FILES=%d' % len(seen))
for p in seen:
    try:
        m.check(p)
    except Exception as e:
        print('ERR|%s|%s' % (os.path.basename(p), e))
print('END')
