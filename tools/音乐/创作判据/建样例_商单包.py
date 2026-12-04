# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-04 | 建「商单交付包」正样本，用于验 品牌歌判据.py 的判别力
"""建样例_商单包.py —— 用真母带切 30s/15s，补齐歌词/合规/封面/话题/合集，产出 判据样例_商单包。
用法：python 建样例_商单包.py [源wav] [输出目录]
"""
import os, sys, wave, shutil

SRC = sys.argv[1] if len(sys.argv) > 1 else r'F:\Daodao\音频母带\少年模样_母带_限幅.wav'
DST = sys.argv[2] if len(sys.argv) > 2 else r'F:\Daodao\判据样例_商单包'
COVER = r'F:\Daodao\_blend_pre0.png'
os.makedirs(DST, exist_ok=True)

with wave.open(SRC, 'rb') as w:
    p = w.getparams()
    full = w.readframes(w.getnframes())
sec = p.nframes / float(p.framerate)


def cut(seconds, name):
    n = int(seconds * p.framerate)
    with wave.open(os.path.join(DST, name), 'wb') as w:
        w.setparams(p)
        w.writeframes(full[:n * p.sampwidth * p.nchannels])


shutil.copy(SRC, os.path.join(DST, '天生拉风_完整版.wav'))
cut(30, '天生拉风_30s.wav')
cut(15, '天生拉风_15s.wav')
open(os.path.join(DST, '天生拉风_竖版.mp4'), 'wb').write(b'\x00' * 2048)

io = open(os.path.join(DST, '天生拉风_歌词.txt'), 'w', encoding='utf-8')
io.write('[主歌]\n清晨的路灯还没熄\n零跑停在那条老街上\n我按下启动听见心跳\n这座城市开始发亮\n'
         '[副歌]\n天生拉风 无需被标签诠释\n天生好故事 一路向前冲\n零跑带我跑过每条街\n风在耳边说别回头\n')
io.close()

io = open(os.path.join(DST, '合规声明.md'), 'w', encoding='utf-8')
io.write('# 发布合规声明\n'
         '- 本内容为品牌合作内容，已在标题/正文显著标明「广告」。\n'
         '- 本曲为 AI 生成合成内容（AIGC）：视频起始画面右上角标注「可能含有AI生成内容」，音频前 2 秒含语音提示。\n'
         '- 依据：《互联网广告管理办法》第九条、《人工智能生成合成内容标识办法》第四条。\n')
io.close()

if os.path.exists(COVER):
    shutil.copy(COVER, os.path.join(DST, '天生拉风_封面.png'))
io = open(os.path.join(DST, '话题清单.txt'), 'w', encoding='utf-8')
io.write('#天生拉风\n#零跑Lafa5\n#AI音乐人\n')
io.close()
io = open(os.path.join(DST, '合集名.txt'), 'w', encoding='utf-8')
io.write('零跑Lafa5\n')
io.close()
print('样例已建 %s（源 %.1fs）' % (DST, sec))
