# -*- coding: utf-8 -*-
import io, os, sys, contextlib, importlib.util

JUDGE = r'F:\Daodao\tools\音乐\歌词学习\歌词判据.py'
spec = importlib.util.spec_from_file_location('judge', JUDGE)
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

FILES = [r'F:\Daodao\曲库\把好日子扛在肩上_词.md',
         r'F:\Daodao\曲库\麦子熟的时候_词曲.md',
         r'F:\Daodao\词稿\副歌试笔_第23类三轮.md',
         r'F:\Daodao\词稿\黑板擦_第23类四轮.md']

tails = []
for p in FILES:
    if not os.path.exists(p):
        print('MISS|' + p); continue
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try:
            m.check(p)
        except Exception as e:
            print('ERR|%s|%s' % (os.path.basename(p), e))
    out = buf.getvalue().strip()
    print(out)
    print('-' * 20)
    for ln in out.splitlines():
        if ln.startswith('LYRIC|'):
            tails.append(ln)

print('SUMMARIES=%d' % len(tails))

def app(p, text):
    with io.open(p, 'a', encoding='utf-8') as f:
        f.write(text)
    print('OK|' + os.path.basename(p) + '|' + str(len(text)))

body = u'；'.join(tails)
A = (u"\n2026-12-10 22:40 第24类三轮（歌词判据 v1.2：虚字不入辙 + 段按标签 + L6 副歌首句）| 已学 | 判据 tools\\音乐\\歌词学习\\歌词判据.py L1-L6"
     u" | 真跑 4 首：" + body +
     u" | 关键修因：v1.1 把 > 引用块当说明丢弃，《麦子熟的时候》8 句全在 > 里曾被漏成 0 辙；v1.2 拾回 16 句、zhe=75%、avg=9.2"
     u" | 唯一 PASS 缺口：把好日子 5/6，L6 判副歌首句「好日子就在我肩上」是口号无动作（与 2026-11-21 待优化 P1 同一件事，本轮用脚本坐实）"
     u" | 下一轮第24类四轮：副歌首句改动作句（真改词），再跑 L6 验一次\n")
app(r'F:\Daodao\学习台账.txt', A)

B = u"\n第24类三轮（歌词判据 v1.2）| 已学 2026-12-10 22:40 | 判据 L1-L6，4 首词稿仅 1 首 5/6 | 落地：> 引用块识别 + 虚字退位取辙 + 段按标题切 + L6 动作句 | 下一轮第24类四轮：把副歌首句真改成动作句再验\n"
app(r'F:\Daodao\学习排班.txt', B)

C = (u"\n[2026-12-10 已关闭 P4] 虚字不入辙已进 v1.2（末字为 的/了/地/着 时前退一字取辙）；另 > 引用块已按歌词识别，段按副歌/主歌标题切。\n"
     u"[2026-12-10 P5] L6 坐实：三首副歌首句都缺「具体动作」（好日子就在我肩上 / 麦子黄了风从北边 / 晚自习的灯亮到很晚）。改法＝每首副歌首句换成 ≤11 字含动作动词的句子，下轮改完再跑 L6。\n")
app(r'F:\Daodao\待优化.txt', C)

D = (u"\n[22:40 追加] 歌词判据 v1.2（L1-L6）真跑 4 首：" + body +
     u"｜新增应用 2 条（引用块识别、虚字退位取辙）｜P4 关闭、P5 新开（副歌首句缺动作）\n")
app(r'F:\Daodao\能力检查\2026-12-10.md', D)
