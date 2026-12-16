# -*- coding: utf-8 -*-
"""歌词判据 v1.3 —— 第24类：v1.2 六条 + L7 副歌记忆句同辙复用 + L8 副歌一×量词对句

v1.2 改动（针对 v1.1 的三处漏）：
  1) 引用块（> 开头）就是歌词行，不再当说明丢弃（《麦子熟的时候》8 句全在 > 里，v1.1 全漏）
  2) 虚字不入辙：末字是 的/了/地/着/吗/呢/啊/吧/么 时，往前退一个字取辙
  3) 段：按「副歌/主歌/桥段/尾声」标题切，其次按空行切
  4) 新增 L6：副歌（含记忆句的那一段）首句 ≤11 字，且含一个动作动词
  5) 表格行取词列时同样套说明词过滤（v1.1 漏了，会把「末字辙」「词句」当歌词）

L1 段内同辙 ≥90%  L2 平均句长 ≤11  L3 最长句 ≤13  L4 记忆句 ≥2  L5 首尾复现  L6 副歌首句  L7 副歌记忆句同辙复用≥2字  L8 副歌一＋量词≥2
末行： LYRIC|file=..|lines=..|blocks=..|zhe=..%|avg=..|max=..|rep=..|gap=..|chorus=..|pass=..|fail=..|PASS|FAIL
"""
import sys, io, re

ZHE = {
    'a': '发花', 'ia': '发花', 'ua': '发花',
    'o': '波梭', 'e': '波梭', 'uo': '波梭',
    'ie': '乜斜', 've': '乜斜',
    'u': '姑苏',
    'i': '一七', 'v': '一七', 'er': '一七',
    'ai': '怀来', 'uai': '怀来',
    'ei': '灰堆', 'ui': '灰堆', 'uei': '灰堆',
    'ao': '遥条', 'iao': '遥条',
    'ou': '由求', 'iu': '由求', 'iou': '由求',
    'an': '言前', 'ian': '言前', 'uan': '言前', 'van': '言前',
    'en': '人辰', 'in': '人辰', 'un': '人辰', 'vn': '人辰',
    'ang': '江阳', 'iang': '江阳', 'uang': '江阳',
    'eng': '中东', 'ing': '中东', 'ong': '中东', 'iong': '中东', 'ueng': '中东',
}
HAN = re.compile(r'[\u4e00-\u9fa5]')
XU = u'的了地着吗呢啊吧么呀嘛'
ACT = u'走跑推扶扛蹲抬落挂摘端捧递抓放挪系擦洗挑背站坐写唱拉收装捡搬抱'
BAD = (u'：', u':', u'—', u'→', u'（', u'(', u'判据', u'来源', u'落地', u'文档', u'http', u'｜',
       u'`', u'py', u'BPM', u'LUFS', u'MIDI', u'辙', u'轮廓', u'音色', u'时长', u'速度', u'成品')
SEC = (u'副歌', u'主歌', u'桥段', u'尾声', u'尾奏')
PUNCT = u'，。、；！？：、“”‘’《》…,.!?;:()（） '


def zhe_of(ch):
    try:
        from pypinyin import lazy_pinyin, Style
    except ImportError:
        return None
    f = lazy_pinyin(ch, style=Style.FINALS, strict=False)
    return ZHE.get(f[0].lower(), None) if f else None


def tail_char(s):
    for ch in reversed(s):
        if HAN.match(ch) and ch not in XU:
            return ch
    return ''


def clean(s):
    for p in PUNCT:
        s = s.replace(p, '')
    return s.strip()


def pick_from_row(row):
    for cell in row.split('|')[1:-1]:
        c = clean(cell); n = len(HAN.findall(c))
        if n >= 2 and n <= 20 and not re.search(r'[0-9]', c) and not any(b in c for b in BAD):
            return c
    return None


def load_blocks(path):
    raw = io.open(path, encoding='utf-8').read().splitlines()
    blocks, cur, name = [], [], u''
    for ln in raw:
        s = ln.strip()
        if s.startswith('#'):
            tag = [k for k in SEC if k in s]
            if tag:
                if cur: blocks.append((name, cur)); cur = []
                name = tag[0]
            continue
        lyric = None
        if s.startswith('>'):
            c = clean(s.lstrip('>').strip())
            if 2 <= len(HAN.findall(c)) <= 20:
                lyric = c
        elif s.startswith('|') and s.count('|') >= 3:
            lyric = pick_from_row(s)
        elif s and not any(b in s for b in BAD):
            c = clean(re.sub(r'^[\-\*\d\.、\s]+', '', s))
            if 2 <= len(HAN.findall(c)) <= 20:
                lyric = c
        if lyric is None:
            if cur:
                blocks.append((name, cur)); cur = []
            continue
        cur.append(lyric)
    if cur:
        blocks.append((name, cur))
    return [(n, b) for n, b in blocks if b]


def nhan(s):
    return len(HAN.findall(s))


def check(path, verbose=False):
    blocks = load_blocks(path)
    lines = [x for _, b in blocks for x in b]
    detail, fail = [], 0

    hit = tot = bad = 0
    for i, (nm, b) in enumerate(blocks):
        if len(b) < 3:
            continue
        zs = [z for z in (zhe_of(tail_char(x)) for x in b) if z]
        if len(zs) < 2:
            continue
        top = max(set(zs), key=zs.count); c = zs.count(top)
        hit += c; tot += len(zs)
        if c / float(len(zs)) < 0.90:
            bad += 1
            detail.append(u'L1 段%d(%s) 同辙 %.0f%% <90%%（主辙%s）' % (i + 1, nm or u'-', c * 100.0 / len(zs), top))
        elif verbose:
            detail.append(u'L1 段%d(%s) %.0f%% %s' % (i + 1, nm or u'-', c * 100.0 / len(zs), top))
    if bad:
        fail += 1
    zhe_all = hit / float(tot) * 100 if tot else 0.0

    lens = [nhan(x) for x in lines]
    avg = sum(lens) / float(len(lens)) if lens else 0
    mx = max(lens) if lens else 0
    if avg > 11:
        fail += 1; detail.append(u'L2 平均句长 %.1f >11' % avg)
    if mx > 13:
        fail += 1; detail.append(u'L3 最长句 %d >13' % mx)

    pos = {}
    for i, x in enumerate(lines):
        if nhan(x) <= 12:
            pos.setdefault(x, []).append(i)
    reps = max([len(v) for v in pos.values()] or [0])
    rep_line = max(pos, key=lambda k: len(pos[k])) if pos else u''
    gap = 0
    for k, v in pos.items():
        if len(v) >= 2:
            gap = max(gap, v[-1] - v[0])
    if reps < 2:
        fail += 1; detail.append(u'L4 无 ≤12 字重复句')
    if lines and gap < 0.6 * len(lines):
        fail += 1; detail.append(u'L5 首尾未复现（间隔 %d / %d 行）' % (gap, len(lines)))

    chorus = u''
    for nm, b in blocks:
        if u'副歌' in nm:
            chorus = b[0]; break
    if not chorus and rep_line:
        for nm, b in blocks:
            if rep_line in b:
                chorus = b[0]; break
    ok6 = bool(chorus) and nhan(chorus) <= 11 and any(a in chorus for a in ACT)
    if not ok6:
        fail += 1
        detail.append(u'L6 副歌首句不合格：%s' % (chorus or u'未找到副歌段'))

    # ---- v1.3 新增（2026-12-16 第十轮可落地 P1）----
    # L7 副歌记忆句 ≤12 字，且与全曲其他句同辙复用 ≥2 个不同汉字
    # L8 副歌（第一处副歌段）里「一＋量词」出现 ≥2 次（学《千千阙歌》复沓对句式）
    QUANT = u'步寸个只条场声次天年句份片颗朵位眼口双张本首段层阵杯碗件回趟遍砖瓦粥饭针线柴米'
    mem, mem_share, ok7 = u'', 0, False
    for nm, b in blocks:
        if u'副歌' in nm:
            for x in b:
                if len(pos.get(x, [])) < 2 or nhan(x) > 12:
                    continue
                zx = zhe_of(tail_char(x))
                hx = set(HAN.findall(x))
                best = 0
                for y in lines:
                    if y == x:
                        continue
                    if zx and zhe_of(tail_char(y)) == zx:
                        best = max(best, len(hx & set(HAN.findall(y))))
                if best >= 2:
                    ok7, mem, mem_share = True, x, best
                    break
            if ok7:
                break
    if not ok7:
        fail += 1
        detail.append(u'L7 副歌无合格记忆句（需 ≤12 字且与他句同辙复用 ≥2 字）')
    elif verbose:
        detail.append(u'L7 副歌记忆句「%s」复用 %d 字' % (mem, mem_share))

    qn, qlines = 0, []
    for nm, b in blocks:
        if u'副歌' in nm:
            for x in b[:4]:
                c = len(re.findall(u'一[' + QUANT + u']', x))
                if c:
                    qn += c; qlines.append(x)
            break
    ok8 = qn >= 2
    if not ok8:
        fail += 1
        detail.append(u'L8 副歌 4 句「一＋量词」只 %d 处 <2（需一×一×/一×量词对句）' % qn)
    elif verbose:
        detail.append(u'L8 副歌一＋量词 %d 处：%s' % (qn, u'／'.join(qlines)))

    for d in detail:
        print(d)
    print('LYRIC|file=%s|lines=%d|blocks=%d|zhe=%.0f%%|avg=%.1f|max=%d|rep=%d|gap=%d|chorus=%s|pass=%d|fail=%d|%s'
          % (path.replace('\\', '/').split('/')[-1], len(lines), len(blocks), zhe_all, avg, mx,
             reps, gap, chorus or '-', 8 - fail, fail, 'PASS' if fail == 0 else 'FAIL'))
    return fail


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(u'用法： python 歌词判据.py <词文件> [--verbose]'); sys.exit(2)
    sys.exit(1 if check(sys.argv[1], '--verbose' in sys.argv) else 0)
