# -*- coding: utf-8 -*-
import io, os, glob, importlib.util

JUDGE = r'F:\Daodao\tools\音乐\歌词学习\歌词判据.py'
spec = importlib.util.spec_from_file_location('judge', JUDGE)
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

SKIP = (u'规则', u'制度', u'增补', u'学习', u'笔记', u'协同')
files = []
for d in (r'F:\Daodao\曲库', r'F:\Daodao\词稿'):
    if os.path.isdir(d):
        for p in glob.glob(os.path.join(d, '*.md')):
            if not any(k in os.path.basename(p) for k in SKIP):
                files.append(p)
print('FILES=%d' % len(files))
ok = 0
for p in sorted(files):
    try:
        m.check(p); ok += 1
    except Exception as e:
        print('ERR|%s|%s' % (os.path.basename(p), e))
print('DONE=%d' % ok)

LOG = r'F:\Daodao\推广草稿\_comment_log.txt'
d = os.path.dirname(LOG)
if not os.path.isdir(d):
    os.makedirs(d)
entry = (u"\n[2026-12-10 22:05] 平台=小红书 账号=道DAO 笔记=《剑不回鞘｜短篇漫画·剑侠》"
         u" 评论人=白泽 评论=用的啥提示词，能否慷慨告知下"
         u" 回复=分三层写：先锁人物（黑短发白短袖的男孩、淡青长发浅青长裙的女孩），再锁季节和光线，最后才写动作和景别；同一角色每次都带同一张参考图，服装发色写死不许改，前后页才连得上。"
         u" 状态=已发出并回读核到（共 2 条评论）\n")
with io.open(LOG, 'a', encoding='utf-8') as f:
    f.write(entry)
print('LOG|OK|%s' % LOG)
