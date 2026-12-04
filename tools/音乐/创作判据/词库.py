# -*- coding: utf-8 -*-
# 程序版本：v1.1 | 2026-12-04 | 第23类三轮：词库扩到常用字全表 + 从实唱数据学走向 + 按轮廓造句
"""词库.py —— 自己的字库：每个字的声调、韵母、十三辙；写词时先查再落笔。

v1.1 三处优化（针对 v1.0 的限制）：
  1) 字表从「自己词作里的 623 字」扩到 GB2312 一级汉字 3755 字 + 语料补齐 —— 查句不再有盲区。
  2) 新增 --stat：拿三首歌 432 个字的真实实唱，统计「声调 × 旋律走向」分布，
     用数据定「哪个调配哪个走向舒服」，不再只靠经验拍脑袋。
  3) 新增 --plan：给一条音高轮廓和一辙，逐字位置列出「同辙且在此走向不倒」的候选字 —— 造句雏形。

用法：
  python 词库.py --build                      重建词库
  python 词库.py --check "风大雨急心不慌忙" --contour 2,2,4,2,0,2,4,7 --base 60
  python 词库.py --rhyme 江阳 --tone 4         列某辙某调可用的字
  python 词库.py --plan 0,2,4,5,4,2,0,2 --rhyme 江阳 [--base 60] [--tones 1,2,4,...]
  python 词库.py --stat                       学：实唱数据的 调×走向 分布
  python 词库.py --selfcheck                  与 W7 口径对齐（11/432）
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
TAG = {'VERSES': 'V', 'VERSES2': 'V2', 'PRECHORUS': 'PC', 'CHORUS': 'C', 'BRIDGE': 'B'}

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
for _z, _fs in ZHE:
    for _f in _fs:
        FINAL2ZHE[_f] = _z


def load(path):
    spec = importlib.util.spec_from_file_location('lib_%d' % (abs(hash(path)) % 100000), path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def info(ch):
    py = pinyin(ch, style=Style.TONE3, neutral_tone_with_five=False, errors='ignore')
    fz = pinyin(ch, style=Style.FINALS, errors='ignore')
    s = py[0][0] if py else ''
    mt = re.search(r'([1-4])$', s)
    tone = int(mt.group(1)) if mt else 0
    fin = (fz[0][0] if fz else '').replace('ü', 'v')
    return tone, fin, FINAL2ZHE.get(fin, '')


def gb1_chars():
    """GB2312 一级汉字 3755 字：编码在 B0A1–D7F9。不上网、不猜，用编码界定常用。"""
    out = set()
    for code in range(0x4E00, 0x9FA6):
        ch = chr(code)
        try:
            b = ch.encode('gb2312')
        except Exception:
            continue
        if len(b) == 2 and 0xB0 <= b[0] <= 0xD7:
            out.add(ch)
    return out


def corpus_chars():
    chars = set()
    for p in (os.path.join(ROOT, '**', '*_词.md'), os.path.join(ROOT, '**', '*_词曲.md')):
        for f in glob.glob(p, recursive=True):
            try:
                chars |= set(re.findall(r'[\u4e00-\u9fff]', io.open(f, encoding='utf-8').read()))
            except Exception:
                pass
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
    base = gb1_chars()
    extra = corpus_chars() - base
    db = {}
    for ch in sorted(base | extra):
        t, fin, z = info(ch)
        db[ch] = [t, fin, z, 1 if ch in base else 0]   # 第4位：1=常用(GB2312 一级)
    io.open(DB, 'w', encoding='utf-8').write(json.dumps(db, ensure_ascii=False, separators=(',', ':')))
    by_z = {}
    for ch, v in db.items():
        by_z.setdefault(v[2] or '无辙', set()).add(ch)
    print('LIB|build|字 %d（常用 %d / 语料补 %d）|辙 %d|%s'
          % (len(db), len(base), len(extra), len(by_z),
             ' '.join('%s%d' % (z, len(s)) for z, s in sorted(by_z.items(), key=lambda x: -len(x[1])))))
    return 0


DBM = None


def load_db():
    global DBM
    if DBM is None:
        if not os.path.exists(DB):
            build()
        DBM = json.loads(io.open(DB, encoding='utf-8').read())
    return DBM


def tone(ch):
    v = load_db().get(ch)
    return v[0] if v else info(ch)[0]


def bad_at(ch, d):
    """单字走向判据（与 W7 同口径）。"""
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


def iter_song_lines():
    for name, path in SONGS:
        m = load(path)
        BASE = getattr(m, 'BASE', {})
        for a in LISTS:
            lines = getattr(m, a, None) or []
            if not lines:
                continue
            tag = TAG[a]
            base = BASE.get(tag if tag in BASE else ('C' if tag != 'V2' else 'V'), 62)
            for text, contour in lines:
                yield name, tag, text, [base + c for c in contour]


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
    if bad:
        db = load_db()
        for i, ch, t, n, d, why in rows:
            if not why:
                continue
            z = db.get(ch, ['', '', ''])[2]
            nxt = (notes[i + 1] - notes[i]) if i + 1 < len(notes) else 0
            same, zhe_only, tone_only = [], [], []
            for c, v in db.items():
                if c == ch or bad_at(c, nxt):
                    continue
                if v[0] == t and (not z or v[2] == z):
                    if v[3]:
                        same.append(c)
                elif z and v[2] == z:
                    zhe_only.append(c)
                elif v[0] == t:
                    tone_only.append(c)
            if same:
                print('    建议 %s → %s（同辙同调，直接换）' % (ch, '、'.join(same[:12])))
            elif zhe_only:
                print('    建议 %s → %s（同辙保韵，调要动；后接 %+d 与该字调相冲）'
                      % (ch, '、'.join(zhe_only[:12]), nxt))
            elif tone_only:
                print('    建议 %s → %s（同调保走向，韵要破；更稳的是改轮廓）'
                      % (ch, '、'.join(tone_only[:12])))
            else:
                print('    建议 %s → 字面无解：后接 %+d 太陡，先改轮廓（+4 拆 +2/+2）再挑字' % (ch, nxt))
    print('LIB|line|倒字 %d/%d' % (bad, len(text)))
    return 1 if bad else 0


def rhyme_list(zhe, t):
    db = load_db()
    out = sorted([c for c, v in db.items() if v[2] == zhe and (t is None or v[0] == t) and v[3]])
    print('LIB|rhyme|%s|调%s|%d 字|%s' % (zhe, t if t else '全', len(out), ''.join(out)))
    return 0


def stat():
    """学：用三首歌的真实实唱，统计「调 × 走向」，看每个调实际都配什么走向。"""
    db = load_db()
    cell = {}
    tone_n = {}
    diff_bad = 0
    diff_n = 0
    for name, tag, text, notes in iter_song_lines():
        for i in range(min(len(text), len(notes)) - 1):
            t = db.get(text[i], [0])[0]
            if not t:
                continue
            d = notes[i + 1] - notes[i]
            rec = cell.setdefault((t, d), [0, 0])
            rec[0] += 1
            if bad_at(text[i], d):
                rec[1] += 1
            tone_n[t] = tone_n.get(t, 0) + 1
            diff_n += 1
            diff_bad += 1 if bad_at(text[i], d) else 0
    NAME = {1: '阴平', 2: '阳平', 3: '上声', 4: '去声'}
    print('══ 实唱里「声调 × 走向」都怎么配（三首歌全部字） ══')
    for t in (1, 2, 3, 4):
        row = sorted([(d, v) for (tt, d), v in cell.items() if tt == t], key=lambda x: -x[1][0])
        good = [d for d, v in row if v[1] == 0]
        common = ' '.join('%+d×%d' % (d, v[0]) for d, v in row[:8])
        print('%s(%d声) %d字｜最常见：%s｜无倒字区间 %+d…%+d'
              % (NAME[t], t, tone_n.get(t, 0), common,
                 min(good) if good else 0, max(good) if good else 0))
    print('LIB|stat|%d 处走向｜倒 %d 处(%.1f%%)' % (diff_n, diff_bad, 100.0 * diff_bad / max(1, diff_n)))
    return 0


def plan(contour, zhe, base=60, tones=None):
    """造句雏形：每个音位列出「同辙 + 此走向不倒」的常用字。"""
    db = load_db()
    notes = [base + c for c in contour]
    print('轮廓 %s（base=%d）｜辙 %s' % (' '.join(str(n) for n in notes), base, zhe))
    for i in range(len(notes)):
        d = (notes[i + 1] - notes[i]) if i + 1 < len(notes) else 0
        want = tones[i] if tones and i < len(tones) else None
        cand = []
        for c, v in db.items():
            if not v[3] or v[2] != zhe:
                continue
            if want and v[0] != want:
                continue
            if i + 1 < len(notes) and bad_at(c, d):
                continue
            cand.append(c)
        print('  %d 音%d %s 调%s → %s' % (i + 1, notes[i], ('%+d' % d) if i + 1 < len(notes) else '—',
                                         want if want else '任',
                                         ''.join(cand[:40]) or '（无）'))
    return 0


def selfcheck():
    tot = badn = 0
    for name, tag, text, notes in iter_song_lines():
        nb = 0
        for i in range(min(len(text), len(notes)) - 1):
            if bad_at(text[i], notes[i + 1] - notes[i]):
                nb += 1
        tot += len(text)
        badn += nb
    print('LIB|selfcheck|合计 倒字 %d/%d(%.0f%%)' % (badn, tot, 100.0 * badn / max(1, tot)))
    return 0


def main(argv):
    if '--build' in argv:
        return build()
    if '--plan' in argv:      # 必须排在 --rhyme 之前：plan 也要 --rhyme 参数
        contour = [int(x) for x in argv[argv.index('--plan') + 1].split(',')]
        zhe = argv[argv.index('--rhyme') + 1]
        base = int(argv[argv.index('--base') + 1]) if '--base' in argv else 60
        tones = [int(x) for x in argv[argv.index('--tones') + 1].split(',')] if '--tones' in argv else None
        return plan(contour, zhe, base, tones)
    if '--rhyme' in argv:
        zhe = argv[argv.index('--rhyme') + 1]
        t = int(argv[argv.index('--tone') + 1]) if '--tone' in argv else None
        return rhyme_list(zhe, t)
    if '--stat' in argv:
        return stat()
    if '--selfcheck' in argv:
        return selfcheck()
    if '--check' in argv:
        text = argv[argv.index('--check') + 1]
        contour = [int(x) for x in argv[argv.index('--contour') + 1].split(',')]
        base = int(argv[argv.index('--base') + 1]) if '--base' in argv else 60
        return check_line(text, contour, base)
    print(__doc__)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
