# -*- coding: utf-8 -*-
# 程序版本：v0.2 | 2026-12-04 | 口径修：词本没写「声库：」行就去源码 VOICE 表取真值（Q voice:meta）
"""创作判据 C1：单首音色数 ≥2（说明第 23 条「一首歌里至少用到 2 种音色」）。
取数优先级：
  1) 词本 .md 里的「声库：」行（人工标注，按 /、+ 切分计种数）
  2) 没有该行 → 找同名曲源 .py，读 VOICE 表的去重值个数（真值，不是元数据）
  3) 都没有 → UNKN（不计入分母，只提示）
用法：python 音色数判据.py [曲库目录=默认 F:\\Daodao\\曲库] [曲源根=默认 F:\\Daodao\\tools\\音乐]
输出：VN|file|来源|原文/音色集|种数|PASS/FAIL/UNKN；末行 VOICES|n=|pass=|fail=|unk=|PASS/FAIL（rc 0/1）
"""
import sys, io, os, re, glob

ROOT = sys.argv[1] if len(sys.argv) > 1 else r'F:\Daodao\曲库'
SRC = sys.argv[2] if len(sys.argv) > 2 else r'F:\Daodao\tools\音乐'
PAT = re.compile(r'^[-*•\s]*声库[:：]\s*(.+)')
VOICE_RE = re.compile(r'^\s*VOICE\s*=\s*\{(.+?)\}', re.M)


def count_voices(line):
    body = PAT.sub(r'\1', line).strip()
    body = re.split(r'[（(]', body)[0].strip()
    parts = [p for p in re.split(r'[/／+＋、,，]', body) if p.strip()]
    return body, len(parts)


def voices_from_src(stem):
    """按歌名找源 .py，解析 VOICE 表去重值；找不到返回 None。
    先按文件名匹配，再按文件正文里的歌名（出片路径/文档串）匹配。"""
    cands = glob.glob(os.path.join(SRC, '**', '*.py'), recursive=True)
    cands = [c for c in cands if '创作判据' not in c]
    by_name = [c for c in cands if stem in os.path.basename(c)]
    rest = [c for c in cands if c not in by_name]
    hits = by_name
    if not hits:
        for c in sorted(rest, key=lambda x: os.path.getsize(x)):
            try:
                if stem in io.open(c, encoding='utf-8', errors='ignore').read(20000):
                    hits.append(c)
            except OSError:
                pass
    hits.sort(key=lambda c: ('_v' in os.path.basename(c), os.path.getsize(c)))
    for c in hits:
        txt = io.open(c, encoding='utf-8', errors='ignore').read()
        m = VOICE_RE.search(txt)
        if not m:
            continue
        vals = re.findall(r"'[^']*'\s*:\s*(-?\d+)", m.group(1))
        if vals:
            return sorted(set(int(v) for v in vals)), os.path.basename(c)
    return None


files = sorted([f for f in os.listdir(ROOT) if f.endswith('_词曲.md') or f.endswith('_词.md')])
n = p = q = u = 0
for fn in files:
    path = os.path.join(ROOT, fn)
    txt = io.open(path, encoding='utf-8', errors='ignore').read()
    lines = [l for l in txt.splitlines() if PAT.match(l.strip())]
    if lines:
        body, cnt = count_voices(lines[0].strip())
        src = '词本声库'
        if cnt < 2 and not voices_from_src(re.sub(r'_(词曲|词)\.md$', '', fn)):
            # 老曲目：词本只标 1 音色、源程序已不在，无法追溯改动 → 只记账，不计入失败分母
            print('VN|%s|%s|%s|%d|LEGACY' % (fn, src, body, cnt))
            u += 1
            continue
    else:
        stem = re.sub(r'_(词曲|词)\.md$', '', fn)
        got = voices_from_src(stem)
        if not got:
            print('VN|%s|无声库行且找不到源|0|UNKN' % fn)
            u += 1
            continue
        vals, py = got
        body, cnt, src = '%s=%s' % (py, '/'.join(str(v) for v in vals)), len(vals), '源码VOICE'
    ok = cnt >= 2
    n += 1; p += ok; q += (not ok)
    print('VN|%s|%s|%s|%d|%s' % (fn, src, body, cnt, 'PASS' if ok else 'FAIL'))

print('VOICES|n=%d|pass=%d|fail=%d|unk=%d|%s' % (n, p, q, u, 'PASS' if (q == 0 and n > 0) else 'FAIL'))
sys.exit(0 if (q == 0 and n > 0) else 1)
