# -*- coding: utf-8 -*-
# 程序版本：v0.1 | 2026-12-03 | 新建，Q-212 的发现者
"""创作判据 C1：单首音色数 ≥2（说明第 23 条「一首歌里至少用到 2 种音色」）。
扫曲库词本 .md，找「声库：」行，按 / 与 + 与 、 切分计种数。
用法：python 音色数判据.py [曲库目录=默认 F:\\Daodao\\曲库]
输出：VN|file|声库原文|种数|PASS/FAIL；末行 VOICES|n=|pass=|fail=|PASS/FAIL（rc 0/1）
"""
import sys, io, os, re

ROOT = sys.argv[1] if len(sys.argv) > 1 else r'F:\Daodao\曲库'
PAT = re.compile(r'^[-*•\s]*声库[:：]\s*(.+)')

def count_voices(line):
    body = PAT.sub(r'\1', line).strip()
    body = re.split(r'[（(]', body)[0].strip()
    parts = [p for p in re.split(r'[/／+＋、,，]', body) if p.strip()]
    return body, len(parts)

files = sorted([f for f in os.listdir(ROOT) if f.endswith('_词曲.md') or f.endswith('_词.md')])
n = p = q = 0
for fn in files:
    path = os.path.join(ROOT, fn)
    txt = io.open(path, encoding='utf-8', errors='ignore').read()
    lines = [l for l in txt.splitlines() if PAT.match(l.strip())]
    if not lines:
        print('VN|%s|无「声库：」行|0|UNKN' % fn)
        continue
    body, cnt = count_voices(lines[0].strip())
    ok = cnt >= 2
    n += 1; p += ok; q += (not ok)
    print('VN|%s|%s|%d|%s' % (fn, body, cnt, 'PASS' if ok else 'FAIL'))

print('VOICES|n=%d|pass=%d|fail=%d|%s' % (n, p, q, 'PASS' if (q == 0 and n > 0) else 'FAIL'))
sys.exit(0 if (q == 0 and n > 0) else 1)
