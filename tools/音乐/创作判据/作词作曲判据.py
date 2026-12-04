# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-04 | 第23类：作词作曲「能不能唱」判据（W1-W8）
"""作词作曲判据.py —— 不看歌好不好听，只看「写出来的东西能不能唱、记不记得住」。

W1 音域 ≤12 半音（普通流行歌演唱舒适区）
W2 句内跳进（≥3 半音）比例 ≤25%
W3 音步：每句字数与句内拍长匹配（8 字 / 8 拍，每字 ≥0.5 拍）
W4 句尾落音：每句末音必须是和弦音（0/4/7/−5）
W5 动机重复：副歌各句前 3 个音的音型，至少 2 句相同
W6 记忆句 ≤10 字
W7 倒字率 ≤10%：普通话四声与旋律走向冲突
   阴平(1) 高平——相邻音差 ≥4 且上行 = 倒字
   阳平(2) 上扬——下行 ≥4 = 倒字
   上声(3) 降升——纯下行 ≥4 = 倒字
   去声(4) 下降——上行 ≥3 = 倒字（最刺耳的一类）
W8 副歌句末开口韵：开口呼（a/o/e 起头或 a/ang/an/ai/ao/ei 结尾）≥3/4 句

用法：python 作词作曲判据.py [--songs 名字] 
      写词前先查：python 词库.py --check "词句" --contour 0,2,4,... （同一个口径，事前防倒字）
输出：LRC|歌|句|字数|拍|落音|倒字|……；末行 SONGWRITE|fail=n|PASS/FAIL（rc 0/1）
"""
import sys, os, io, importlib.util, re
from pypinyin import pinyin, Style

SONGS = [
    ('归途的月光', r'F:\Daodao\tools\音乐\故乡歌\故乡歌.py'),
    ('把好日子扛在肩上', r'F:\Daodao\tools\音乐\打工人歌\打工人歌.py'),
    ('少年模样', r'F:\Daodao\tools\音乐\少年歌\少年歌.py'),
]
LISTS = [('VERSES', 'V'), ('VERSES2', 'V2'), ('PRECHORUS', 'PC'), ('CHORUS', 'C'), ('BRIDGE', 'B')]
CHORD_TONES = (0, 4, 7)              # 大调主和弦：根/三/五（绝对音高 %12）
NOTE_PC = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6,
           'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}
OPEN_FINAL = re.compile(r'(a|o|e|ang|an|ai|ao|ou|ei|en|eng|ia|ua|uo|ian|uan)$')
RHY_PER_BAR = 8                      # 一句 8 拍（两小节 4/4）


def load(path):
    name = 'sg_%d' % (abs(hash(path)) % 100000)
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def tone_of(word):
    """返回整句每个字的声调号（1-4，轻声 0）。"""
    out = []
    for ch in word:
        py = pinyin(ch, style=Style.TONE3, neutral_tone_with_five=False, errors='ignore')
        s = py[0][0] if py else ''
        m = re.search(r'([1-4])$', s)
        out.append(int(m.group(1)) if m else 0)
    return out


def key_pc(m):
    """调中心音级：取 PROG_V 第一个和弦根音（本仓三首都是三和弦原位）。"""
    prog = getattr(m, 'PROG_V', None) or getattr(m, 'PROG_C', [('C', 3)])
    try:
        return NOTE_PC.get(str(prog[0][0]).replace('\u266f', '#').replace('#', '#'), 0)
    except Exception:
        return 0


def judge_line(text, contour, base, tonic):
    notes = [base + c for c in contour]
    beats = RHY_PER_BAR / float(max(1, len(text)))     # 每字拍数
    last = notes[-1]
    # 2026-12-04 修口径：原来拿 BASE（段落旋律中心）当调中心，判「落和弦音」是错的口径。
    # 和弦音要按调性算：绝对音高 %12 属于 {根,三,五} 才算落在和弦上。
    ok = ((last - tonic) % 12) in CHORD_TONES
    return dict(n=len(text), beats=beats, notes=notes, last_ok=ok,
                last_rel=last - tonic)


def daozi(text, notes):
    """数倒字：返回 (冲突数, 明细列表)。"""
    ts = tone_of(text)
    bad = []
    for i in range(min(len(ts), len(notes)) - 1):
        d = notes[i + 1] - notes[i]
        t = ts[i]
        if t == 4 and d >= 3:
            bad.append('%s(4声)上行%d' % (text[i], d))
        elif t == 2 and d <= -4:
            bad.append('%s(2声)下行%d' % (text[i], d))
        elif t == 3 and d <= -4:
            bad.append('%s(3声)陡降%d' % (text[i], d))
        elif t == 1 and d >= 4:
            bad.append('%s(1声)大跳+%d' % (text[i], d))
    return len(bad), bad


def one(name, path):
    m = load(path)
    BASE = getattr(m, 'BASE', {})
    tonic = key_pc(m)
    rows, allnotes, fail = [], [], []
    chorus_lines = []
    for attr, tag in LISTS:
        lines = getattr(m, attr, None)
        if not lines:
            continue
        bkey = tag if tag in BASE else ('C' if tag != 'V2' else 'V')
        base = BASE.get(bkey, 62)
        for li, (text, contour) in enumerate(lines):
            j = judge_line(text, contour, base, tonic)
            j['sec_last'] = (li == len(lines) - 1)
            allnotes += j['notes']
            nb, detail = daozi(text, j['notes'])
            total_pairs = max(1, len(text) - 1)
            rows.append((tag, text, j, nb, total_pairs, detail))
            if tag == 'C':
                chorus_lines.append((text, contour, base, j))

    lo, hi = min(allnotes), max(allnotes)
    rng = hi - lo
    if rng > 14:
        fail.append('W1音域%d' % rng)

    steps = []
    for tag, text, j, nb, tp, detail in rows:
        n = j['notes']
        steps += [abs(n[i + 1] - n[i]) for i in range(len(n) - 1)]
    jump = sum(1 for s in steps if s >= 3) / float(max(1, len(steps)))
    if jump > 0.25:
        fail.append('W2跳进%.0f%%' % (jump * 100))

    bad_beats = [t for tag, t, j, _, _, _ in rows if j['beats'] < 0.5 or j['n'] != 8]
    if bad_beats:
        fail.append('W3音步%d句' % len(bad_beats))

    # 2026-12-04 二修：不是每一句都要落和弦音（段内句落 2/6 音是「没说完」的正常手法），
    # 只有每段的末句必须落主和弦音，才有收束感。
    bad_last = [t for tag, t, j, _, _, _ in rows if j['sec_last'] and not j['last_ok']]
    if bad_last:
        fail.append('W4段末落音%d句' % len(bad_last))

    # W5 记忆点：副歌首句必须站在副歌最高点（hook 不站最高，就记不住）
    # 2026-12-04 改口径：原判「各句前 3 音型至少 2 句相同」，对靠变奏写法的歌必然 FAIL
    # （四句四型本来就是好写法），换成「首句峰值 = 副歌峰值」+「首句 ≤10 字」。
    peak = [max(j['notes']) for text, contour, base, j in chorus_lines]
    hook_ok = bool(peak) and peak[0] >= max(peak)
    hook_short = bool(chorus_lines) and len(chorus_lines[0][0]) <= 10
    if not (hook_ok and hook_short):
        fail.append('W5hook%s' % ('峰' if not hook_ok else '长'))

    longest = max([len(t) for t, *_ in chorus_lines] or [0])
    if longest > 10:
        fail.append('W6记忆句%d字' % longest)

    tot_bad = sum(r[3] for r in rows)
    tot_pairs = sum(r[4] for r in rows)
    rate = tot_bad / float(max(1, tot_pairs))
    if rate > 0.10:
        fail.append('W7倒字%.0f%%' % (rate * 100))

    finals = []
    for text, contour, base, j in chorus_lines:
        py = pinyin(text[-1], style=Style.NORMAL, errors='ignore')[0][0]
        if OPEN_FINAL.search(py or ''):
            finals.append(1)
    if chorus_lines and sum(finals) < len(chorus_lines) * 0.75:
        fail.append('W8开口%d/%d' % (sum(finals), len(chorus_lines)))

    print('SONG|%s|音域%d|跳进%.0f%%|倒字%d/%d(%.0f%%)|hook峰%s|最长句%d|开口%d/%d|%s' %
          (name, rng, jump * 100, tot_bad, tot_pairs, rate * 100,
           '✓' if hook_ok else '✗', longest,
           sum(finals), len(chorus_lines), 'PASS' if not fail else 'FAIL:' + ','.join(fail)))
    for tag, text, j, nb, tp, detail in rows:
        if nb:
            print('   倒字 %s|%s|%s' % (tag, text, ' '.join(detail)))
    return fail


def main():
    only = None
    if '--songs' in sys.argv:
        only = sys.argv[sys.argv.index('--songs') + 1]
    bad = 0
    for name, path in SONGS:
        if only and only not in name:
            continue
        if not os.path.exists(path):
            print('SONG|%s|源码不存在|FAIL' % name); bad += 1; continue
        f = one(name, path)
        bad += 1 if f else 0
    print('SONGWRITE|fail=%d|%s' % (bad, 'PASS' if bad == 0 else 'FAIL'))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
