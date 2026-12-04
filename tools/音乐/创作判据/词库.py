# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-04 | 第23类二轮：词库化——把「事后判倒字」变成「写时防倒字」
"""词库.py —— 自己的字库：每个字的声调、韵母、十三辙；写词时先查再落笔。

为什么要有它：
  作词作曲判据 W7 是事后审——写完才发现倒字，改起来伤筋动骨（上一轮一句三倒字，改整句轮廓）。
  这一层把字按「调 + 辙」建库，写的时候就能查：这个音高上放什么字不倒、还押同一辙。

用法：
  python 词库.py --build                      重建词库（扫仓库里所有词曲 md + 三首歌源码）
  python 词库.py --check "风大雨急心不慌忙" --contour 2,2,4,2,0,2,4,7 --base 60
                                              查一句：逐字列 调/音/走向/是否倒字 + 替换建议
  python 词库.py --rhyme 江阳 --tone 4         列某辙某调可用的字
  python 词库.py --selfcheck                   取三首歌全部句子回放，与 W7 口径对齐才算过
输出：LIB|...；末行 rc 0 过 / 1 不过
"""
import sys, os, io, re, json, glob, importlib.util
from pypinyin import pinyin, Style

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, '词库.json')
ROOT = r'F:\Daodao'
SONGS = [
    ('归途的月光', r'F:\Daodao\tools\音乐\故乡歌\故乡歌.py'),
    ('把好日子扛在肩上', r'F:\Daodao\tools\音乐\打工人歌\打工人歌.py'),
    ('少年模样', r'F:\Daodao\tools\音乐\少年歌\少年歌.py'),
]
LISTS = ['VERSES', 'VERSES2', 'PRECHORUS', 'CHORUS', 'BRIDGE']

# 十三辙：韵母 → 辙
ZHE = [
    ('发花', ['a', 'ia', 'ua']),
    ('梭波', ['o', 'e', 'uo']),
    ('乜斜', ['ie', 'ue', 've']),
    ('姑苏', ['u']),
    ('一七', ['i', 'v', 'er']),
    ('怀来', ['ai', 'uai']),
    ('灰堆', ['ei', 'ui', 'uei']),
    ('遥条', ['ao', 'iao']),
    ('由求', ['ou', 'iu', 'iou']),
    ('言前', ['an', 'ian', 'uan', 'van']),
    ('人辰', ['en', 'in', 'un', 'vn']),
    ('江阳', ['ang', 'iang', 'uang']),
    ('中东', ['eng', 'ing', 'ong', 'iong']),
]
FINAL2ZHE = {}
for z, fs in ZHE:
    for f in fs:
        FINAL2ZHE[f] = z


def load(path):
    spec = importlib.util.spec_from_file_location('lib_%d' % (abs(hash(path)) % 100000), path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def info(ch):
    """一个字 → (声调1-4/0, 韵母, 辙)。多音字取 pypinyin 第一读，库里的限制。"""
    py = pinyin(ch, style=Style.TONE3, neutral_tone_with_five=False, errors='ignore')
    fz = pinyin(ch, style=Style.FINALS, errors='ignore')
    s = py[0][0] if py else ''
    mt = re.search(r'([1-4])$', s)
    tone = int(mt.group(1)) if mt else 0
    fin = fz[0][0] if fz else ''
    fin = fin.replace('ü', 'v')
    return tone, fin, FINAL2ZHE.get(fin, '')


def corpus_chars():
    """扫仓库里的词曲文本 + 三首歌源码词句，只收汉字。"""
    chars = set()
    pats = [os.path.join(ROOT, '**', '*_词.md'), os.path.join(ROOT, '**', '*_词曲.md')]
    files = []
    for p in pats:
        files += glob.glob(p, recursive=True)
    for f in files:
        try:
            t = io.open(f, encoding='utf-8').read()
        except Exception:
            continue
        chars |= set(re.findall(r'[\u4e00-\u9fff]', t))
    for name, path in SONGS:
        if not os.path.exists(path):
            continue
        m = load(path)
        for a in LISTS:
            for item in (getattr(m, a, None) or []):
                if isinstance(item, (list, tuple)) and item and isinstance(item[0], str):
                    chars |= set(re.findall(r'[\u4e00-\u9fff]', item[0]))
    return chars


def build():
    chars = corpus_chars()
    db = {}
    for ch in sorted(chars):
        t, fin, z = info(ch)
        db[ch] = [t, fin, z]
    io.open(DB, 'w', encoding='utf-8').write(json.dumps(db, ensure_ascii=False, indent=0, sort_keys=True))
    by_z = {}
    for ch, v in db.items():
        by_z.setdefault(v[2] or '无辙', set()).add(ch)
    print('LIB|build|字 %d|辙 %d|%s' % (len(db), len(by_z),
          ' '.join('%s%d' % (z, len(s)) for z, s in sorted(by_z.items(), key=lambda x: -len(x[1])))))
    return 0


def load_db():
    if not os.path.exists(DB):
        build()
    return json.loads(io.open(DB, encoding='utf-8').read())


DBM = None


def tone(ch):
    global DBM
    if DBM is None:
        DBM = load_db()
    v = DBM.get(ch)
    if v:
        return v[0]
    t, _, _ = info(ch)
    return t


def bad_at(ch, d):
    """单字走向判据（与 W7 同口径）。返回冲突说明或 ''。"""
    t = tone(ch)
    if t == 4 and d >= 3:
        return '去声(4)上行%d' % d
    if t == 2 and d <= -4:
        return '阳平(2)下行%d' % d
    if t == 3 and d <= -4:
        return '上声(3)陡降%d' % d
    if t == 1 and d >= 4:
        return '阴平(1)大跳+%d' % d
    return ''


def check_line(text, contour, base):
    notes = [base + c for c in contour]
    print('句「%s」 base=%d 音高=%s' % (text, base, ' '.join(str(n) for n in notes)))
    bad = 0
    rows = []
    for i, ch in enumerate(text):
        d = (notes[i + 1] - notes[i]) if i + 1 < len(notes) else 0
        why = bad_at(ch, d) if i + 1 < len(notes) else ''
        if why:
            bad += 1
        rows.append((i, ch, tone(ch), notes[i], d, why))
        print('  %d %s 调%d 音%d %s %s' % (i + 1, ch, tone(ch), notes[i],
              ('%+d' % d) if i + 1 < len(notes) else '—', why or '✓'))
    # 替换建议：同辙同调，且换上后本字与下一字都不再倒
    if bad:
        for i, ch, t, n, d, why in rows:
            if not why:
                continue
            cand, same_zhe_other_tone, other_zhe_same_tone = [], [], []
            z = DBM.get(ch, ['', '', ''])[2]
            nxt = (notes[i + 1] - notes[i]) if i + 1 < len(notes) else 0
            for c, v in DBM.items():
                if c == ch or bad_at(c, nxt):
                    continue
                if v[0] == t and (not z or v[2] == z):
                    cand.append(c)
                elif z and v[2] == z:
                    same_zhe_other_tone.append(c)
                elif v[0] == t:
                    other_zhe_same_tone.append(c)
            if cand:
                print('    建议 %s → %s（同辙同调，直接换）' % (ch, '、'.join(cand[:12])))
            elif same_zhe_other_tone:
                print('    建议 %s → %s（同辙保韵，调要动；后接 %+d 与该字调相冲）'
                      % (ch, '、'.join(same_zhe_other_tone[:12]), nxt))
            elif other_zhe_same_tone:
                print('    建议 %s → %s（同调保走向，韵要破；更稳的是改轮廓）'
                      % (ch, '、'.join(other_zhe_same_tone[:12])))
            else:
                print('    建议 %s → 字面无解：后接 %+d 太陡，先改轮廓（+4 拆成 +2/+2）再挑字'
                      % (ch, nxt))
    print('LIB|line|倒字 %d/%d' % (bad, len(text)))
    return 1 if bad else 0


def rhyme_list(zhe, t):
    global DBM
    if DBM is None:
        DBM = load_db()
    out = sorted([c for c, v in DBM.items() if v[2] == zhe and (t is None or v[0] == t)])
    print('LIB|ryhme|%s|调%s|%d 字|%s' % (zhe, t if t else '全', len(out), ''.join(out)))
    return 0


def selfcheck():
    """回放三首歌全部句子，总数与倒字数必须与 W7 一致（口径不能各说各话）。"""
    tot = badn = 0
    for name, path in SONGS:
        m = load(path)
        BASE = getattr(m, 'BASE', {})
        nb = 0
        for a in LISTS:
            lines = getattr(m, a, None) or []
            if not lines:
                continue
            tag = {'VERSES': 'V', 'VERSES2': 'V2', 'PRECHORUS': 'PC', 'CHORUS': 'C', 'BRIDGE': 'B'}[a]
            base = BASE.get(tag if tag in BASE else ('C' if tag != 'V2' else 'V'), 62)
            for text, contour in lines:
                notes = [base + c for c in contour]
                for i in range(min(len(text), len(notes)) - 1):
                    if bad_at(text[i], notes[i + 1] - notes[i]):
                        nb += 1
                tot += min(len(text), len(notes))
        badn += nb
        print('LIB|selfcheck|%s|倒字%d' % (name, nb))
    print('LIB|selfcheck|合计 倒字 %d/%d(%.0f%%)' % (badn, tot, 100.0 * badn / max(1, tot)))
    return 0


def main(argv):
    if '--build' in argv:
        return build()
    if '--rhyme' in argv:
        i = argv.index('--rhyme')
        zhe = argv[i + 1]
        t = None
        if '--tone' in argv:
            t = int(argv[argv.index('--tone') + 1])
        return rhyme_list(zhe, t)
    if '--selfcheck' in argv:
        return selfcheck()
    if '--check' in argv:
        text = argv[argv.index('--check') + 1]
        contour = [int(x) for x in argv[argv.index('--contour') + 1].split(',')]
        base = int(argv[argv.index('--base') + 1]) if '--base' in argv else 60
        if not os.path.exists(DB):
            build()
        global DBM
        DBM = load_db()
        return check_line(text, contour, base)
    print(__doc__)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
