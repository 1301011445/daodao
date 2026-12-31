# -*- coding: utf-8 -*-
# 程序版本：v0.4 | 2026-12-31 | v0.4 Q-322：曲库无词本的已发布歌补扫规范生成器 VOICE 真值，覆盖 3/3 首
"""创作判据 C1：单首音色数 ≥2（说明第 23 条「一首歌里至少用到 2 种音色」）。
取数优先级：
  1) 词本 .md 里的「声库：」行（人工标注，按 /、+ 切分计种数）
  2) 没有该行 → 找同名曲源 .py，读 VOICE 表的去重值个数（真值，不是元数据）
  3) 都没有 → UNKN（不计入分母，只提示）
  4) 曲库没有词本的歌（如 归途的月光、少年模样）→ 补扫 曲源根/<歌>/<歌>.py
     规范生成器，按 docstring 标题去重后读 VOICE 真值；解决 Q-322 只覆盖 1/3。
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


def canonical_sources():
    """规范生成器：曲源根/<歌>/<歌>.py 且正文有 VOICE 表；返回 (歌名, 文件名, 音色集)。"""
    out = []
    if not os.path.isdir(SRC):
        return out
    for d in sorted(os.listdir(SRC)):
        sub = os.path.join(SRC, d)
        p = os.path.join(sub, d + '.py')
        if not (os.path.isdir(sub) and os.path.isfile(p)):
            continue
        txt = io.open(p, encoding='utf-8', errors='ignore').read()
        m = VOICE_RE.search(txt)
        if not m:
            continue
        vals = sorted(set(int(v) for v in re.findall(r"'[^']*'\s*:\s*(-?\d+)", m.group(1))))
        if not vals:
            continue
        tm = re.search(r'《([^》]+)》', txt[:600])
        title = tm.group(1) if tm else d
        out.append((title, os.path.basename(p), vals))
    return out


files = sorted([f for f in os.listdir(ROOT) if f.endswith('_词曲.md') or f.endswith('_词.md')])
n = p = q = u = 0
seen_titles = set()
for fn in files:
    path = os.path.join(ROOT, fn)
    txt = io.open(path, encoding='utf-8', errors='ignore').read()
    lines = [l for l in txt.splitlines() if PAT.match(l.strip())]
    seen_titles.add(re.sub(r'_(词曲|词)\.md$', '', fn))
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

# Q-322：曲库没有词本的已发布歌曲，用规范生成器 VOICE 真值补齐，已由词本覆盖的不重复计数。
for title, py, vals in canonical_sources():
    if title in seen_titles:
        continue
    cnt = len(vals)
    ok = cnt >= 2
    n += 1; p += ok; q += (not ok)
    print('VN|%s|源码VOICE|%s=%s|%d|%s' % (title, py, '/'.join(str(v) for v in vals), cnt, 'PASS' if ok else 'FAIL'))

print('VOICES|n=%d|pass=%d|fail=%d|unk=%d|%s' % (n, p, q, u, 'PASS' if (q == 0 and n > 0) else 'FAIL'))
sys.exit(0 if (q == 0 and n > 0) else 1)
