# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-04 | 第 22 类：品牌主题曲商单交付链判据（B1-B9）
"""品牌歌判据.py —— 判一个「商单交付目录」够不够格发出去。

用法：
  python 品牌歌判据.py <商单目录> [--brand 零跑] [--slogan 天生拉风]
目录约定（文件名里带这些关键词即可，不分大小写）：
  *完整版*.wav / *30s*.wav / *15s*.wav / *竖版*.mp4
  *歌词*.txt（必须有 [副歌] 段标记）/ *合规*.md|txt
  *封面*.png|jpg|webp / *话题*.txt / *合集*.txt
输出：BRAND|<B1..B9>=PASS/FAIL|明细|fail=n|PASS/FAIL（rc 0/1）

判据来源：
  B1 150–200s：本仓 3 分钟档口径
  B6「广告」：《互联网广告管理办法》第九条 + 市场监管总局《互联网广告可识别性执法指南》第六/十条
  B7 AIGC 标识：《人工智能生成合成内容标识办法》（2025-09-01 施行）第四条
  B4/B5：第 22 类学习（零跑 Lafa5 × Yuri《天生拉风》实测）
"""
import sys, os, re, wave, io

KW = dict(
    full=r'完整|full', s30=r'30\s*s|30秒', s15=r'15\s*s|15秒',
    vert=r'竖版|竖屏|vertical|9x16|1080x1920',
    lyric=r'歌词|lyric', comp=r'合规|compliance|声明',
    cover=r'封面|cover', topic=r'话题|topic|tag', coll=r'合集|collection',
)
IMG_EXT = ('.png', '.jpg', '.jpeg', '.webp')
KEYS = ('B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'B8', 'B9')


def dur(path):
    try:
        with wave.open(path, 'rb') as w:
            return w.getnframes() / float(w.getframerate())
    except Exception:
        return None


def find(files, pat, exts=None):
    out = []
    for f in files:
        if exts and not f.lower().endswith(exts):
            continue
        if re.search(pat, os.path.basename(f), re.I):
            out.append(f)
    return out


def read(p):
    return io.open(p, encoding='utf-8', errors='ignore').read()


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        print('用法：python 品牌歌判据.py <商单目录> [--brand X] [--slogan Y]')
        return 1
    root = args[0]
    brand = slogan = ''
    for i, a in enumerate(sys.argv):
        if a == '--brand' and i + 1 < len(sys.argv):
            brand = sys.argv[i + 1]
        if a == '--slogan' and i + 1 < len(sys.argv):
            slogan = sys.argv[i + 1]
    if not os.path.isdir(root):
        print('BRAND|目录不存在|FAIL')
        return 1

    files = []
    for d, _, fs in os.walk(root):
        for f in fs:
            files.append(os.path.join(d, f))

    res = {}

    fulls = find(files, KW['full'], ('.wav',))
    ds = [d for d in (dur(p) for p in fulls) if d]
    res['B1'] = any(150 <= d <= 200 for d in ds)
    b1n = ','.join('%.1f' % d for d in ds) or '无完整版'

    res['B2'] = bool(find(files, KW['s30'], ('.wav', '.mp4', '.mp3'))) and \
        bool(find(files, KW['s15'], ('.wav', '.mp4', '.mp3')))
    res['B3'] = bool(find(files, KW['vert'], ('.mp4', '.mov')))

    lyrics = find(files, KW['lyric'], ('.txt',))
    b4, b4n = False, '无歌词文件'
    b5, b5n = False, '无歌词文件'
    if lyrics:
        txt = read(lyrics[0])
        lines = [l.strip() for l in txt.splitlines() if l.strip() and not l.strip().startswith('[')]
        if brand and lines:
            idx = [i for i, l in enumerate(lines) if brand in l]
            b4 = len(idx) >= 2 and idx[0] <= len(lines) / 2.0
            b4n = '品牌词%d次/首现第%s行(共%d行)' % (len(idx), (idx[0] + 1) if idx else '-', len(lines))
        else:
            b4n = '未给 --brand'
        m = re.search(r'\[副歌\](.*?)(?=\n\s*\[|\Z)', txt, re.S)
        chorus = m.group(1) if m else ''
        if not chorus:
            b5n = '歌词无 [副歌] 标记'
        elif not slogan:
            b5n = '未给 --slogan'
        else:
            key = re.split(r'[，,。！!\s]', slogan)[0][:4]
            b5 = len(key) >= 2 and key in chorus
            b5n = '副歌找「%s」→%s' % (key, '有' if b5 else '没有')
    res['B4'], res['B5'] = b4, b5

    comp = find(files, KW['comp'], ('.md', '.txt'))
    ctxt = read(comp[0]) if comp else ''
    res['B6'] = ('广告' in ctxt)
    res['B7'] = bool(re.search(r'AIGC|AI\s*生成|人工智能生成', ctxt, re.I))
    res['B8'] = bool(find(files, KW['cover'], IMG_EXT))

    tops = find(files, KW['topic'], ('.txt',))
    tags = re.findall(r'#[^\s#]+', read(tops[0])) if tops else []
    coll = find(files, KW['coll'], ('.txt',))
    res['B9'] = len(tags) >= 3 and bool(coll)
    b9n = '话题%d个/合集%s' % (len(tags), '有' if coll else '无')

    fails = [k for k in KEYS if not res[k]]
    bits = ['%s=%s' % (k, 'PASS' if res[k] else 'FAIL') for k in KEYS]
    print('BRAND|%s|B1_%s|B4_%s|B5_%s|B9_%s|fail=%d|%s' %
          ('|'.join(bits), b1n, b4n, b5n, b9n, len(fails),
           'PASS' if not fails else 'FAIL'))
    return 0 if not fails else 1


if __name__ == '__main__':
    sys.exit(main())
