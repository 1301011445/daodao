# -*- coding: utf-8 -*-
"""歌词判据 v1.0 —— 第24类歌词学习落地（3 首经典：童年/橄榄树/夫妻双双把家还）

L1 段内同辙率：空行分段，每段（句数≥3）末字必须 ≥90% 落在同一辙（十三辙归并）
L2 平均句长：全曲平均 ≤11 字（副歌型语感，超过就是念稿）
L3 最长句：单句 ≤13 字（长句要拆，靠前奏/间奏补长不靠拉句子）
L4 记忆句：至少一句 ≤12 字，出现 ≥2 次

用法： python 歌词判据.py <词文件> [--verbose]
末行： LYRIC|file=..|lines=..|zhe=..|avg=..|max=..|rep=..|pass=..|fail=..|PASS|FAIL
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


def final_of(ch):
    try:
        from pypinyin import lazy_pinyin, Style
    except ImportError:
        return None
    f = lazy_pinyin(ch, style=Style.FINALS, strict=False)
    return f[0] if f else None


def zhe_of(ch):
    f = final_of(ch)
    if not f:
        return None
    return ZHE.get(f.lower(), None)


def load_lines(path):
    raw = io.open(path, encoding='utf-8').read().splitlines()
    blocks, cur = [], []
    for ln in raw:
        s = ln.strip()
        if (not s) or s.startswith('#') or s.startswith('|') or s.startswith('>'):
            if cur:
                blocks.append(cur)
                cur = []
            continue
        s = re.sub(r'^[\-\*\d\.、\s]+', '', s)
        s = re.sub(r'[（(].*?[)）]', '', s)
        s = s.replace('，', '').replace('。', '').replace('、', '').replace('；', '').replace('！', '').replace('？', '').replace('：', '').replace('“', '').replace('”', '').replace(' ', '')
        if len(HAN.findall(s)) >= 2:
            cur.append(s)
    if cur:
        blocks.append(cur)
    return blocks


def nhan(s):
    return len(HAN.findall(s))


def check(path, verbose=False):
    blocks = load_lines(path)
    detail, fail = [], 0
    # L1
    zhe_hit, zhe_tot, blocks_bad = 0, 0, 0
    for bi, b in enumerate(blocks):
        if len(b) < 3:
            continue
        zs = [zhe_of(x[-1]) for x in b]
        good = [z for z in zs if z]
        if len(good) < 2:
            continue
        top, cnt = max(((z, good.count(z)) for z in set(good)), key=lambda t: t[1])
        rate = cnt / float(len(good))
        zhe_hit += cnt; zhe_tot += len(good)
        if rate < 0.90:
            blocks_bad += 1
            detail.append('L1 第%d段 同辙率 %.0f%% < 90%%（主辙 %s）' % (bi + 1, rate * 100, top))
        elif verbose:
            detail.append('L1 第%d段 %.0f%% 主辙 %s' % (bi + 1, rate * 100, top))
    if blocks_bad:
        fail += 1
    rate_all = (zhe_hit / float(zhe_tot) * 100) if zhe_tot else 0.0

    # L2 / L3
    lens = [nhan(x) for b in blocks for x in b]
    avg = sum(lens) / float(len(lens)) if lens else 0
    mx = max(lens) if lens else 0
    if avg > 11:
        fail += 1; detail.append('L2 平均句长 %.1f > 11' % avg)
    if mx > 13:
        fail += 1; detail.append('L3 最长句 %d > 13' % mx)

    # L4
    reps = 0
    seen = {}
    for x in [y for b in blocks for y in b]:
        if nhan(x) <= 12:
            seen[x] = seen.get(x, 0) + 1
    reps = max(seen.values()) if seen else 0
    rep_line = max(seen, key=seen.get) if seen else ''
    if reps < 2:
        fail += 1; detail.append('L4 没有 ≤12 字重复句（最长重复 %d 次）' % reps)

    for d in detail:
        print(d)
    print('LYRIC|file=%s|lines=%d|blocks=%d|zhe=%.0f%%|avg=%.1f|max=%d|rep=%d(%s)|pass=%d|fail=%d|%s'
          % (path.replace('\\', '/').split('/')[-1], len(lens), len(blocks), rate_all, avg, mx,
             reps, rep_line, 4 - fail, fail, 'PASS' if fail == 0 else 'FAIL'))
    return fail


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('用法： python 歌词判据.py <词文件> [--verbose]')
        sys.exit(2)
    sys.exit(1 if check(sys.argv[1], '--verbose' in sys.argv) else 0)
