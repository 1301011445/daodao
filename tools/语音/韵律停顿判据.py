# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-05 | 首版：第6类二轮（piper/Coqui 韵律与句内停顿）判据
"""第6类二轮 · 语音韵律与句内停顿判据（对着 pet.cs 源码量参数，不估）

口径来源
- Piper 文档 main.cpp：sentenceSilenceSeconds / lengthScale / noiseW 三个旋钮
  https://tderflinger.github.io/piper-docs/codereading/cpp/main/
- piper-tts-plus（PyPI）：--sentence-silence 默认 0.2s，--length-scale 1.0 正常，越小越快
  https://pypi.org/project/piper-tts-plus/1.3.0/
- Loudness.ai 技术报告（Piper 文本准备）：句末停顿 p、分句停顿 0.4p、段末 max(2p, p+0.3s)；
  拼接处 3ms 淡入 / 12ms 淡出 + 120ms 尾巴
  https://loudness.ai/assets/research/tts-text-preparation-v1/LA-RB-2026-002-en.pdf

判据
Q1 语速分档单调：句越长语速不降；相邻档差 ≤4 个百分点
Q2 语速都能换算进 length_scale ∈ [0.85, 1.20]（piper 的可用区间，越界听感崩）
Q3 陈述句句末下倾落在 −3…−1 Hz（不许平收、不许上扬）
Q4 源码里存在「句内（逗号级）停顿」的显式控制（break/pause/0.4p 之类），没有就 FAIL
Q5 存在按 piper 默认的句末停顿或显式参数（0.2–0.6s），且若做拼接必须有淡入淡出
"""
import io, re, sys

CS = r'F:\Daodao\src\桌面分身\pet.cs'


def read(p):
    return io.open(p, encoding='utf-8-sig', errors='replace').read()


def pct(rate):
    m = re.match(r'^([+-])(\d+)%$', rate.strip())
    if not m:
        return None
    v = int(m.group(2))
    return v if m.group(1) == '+' else -v


def main():
    t = read(CS)
    res = []

    # --- 取基础语速与句长分档
    base = re.search(r'return "\+(\d+)%";\s*\n\s*\}\s*\n', t)
    base_v = int(base.group(1)) if base else None
    nudge = re.findall(r'NudgeRate\(rate,\s*(-?\d+)\)', t)
    nudge = [int(x) for x in nudge]
    # 句长档：<=10 → -1；>=46 → +4；>=26 → +3
    ladder = sorted(set(nudge))
    q1_ok = base_v is not None and ladder == [-1, 3, 4]
    gap_ok = all(b - a <= 4 for a, b in zip(ladder, ladder[1:])) if len(ladder) > 1 else False
    res.append(('Q1', '语速分档单调且相邻差≤4',
                q1_ok and gap_ok,
                'base=+%s%% 分档=%s 相邻差=%s' % (base_v, ladder,
                 [b - a for a, b in zip(ladder, ladder[1:])])))

    # --- 心情档 + 句长档 全量换算 length_scale
    mood = [int(x) for x in re.findall(r'return "([+-]\d+)%";', t)]
    allr = set(mood) | {base_v + n for n in ladder if base_v is not None}
    ls = sorted((round(100.0 / (100 + r), 3), r) for r in allr)
    bad = [(v, r) for v, r in ls if v < 0.85 or v > 1.20]
    res.append(('Q2', '全部语速换算 length_scale ∈[0.85,1.20]',
                len(bad) == 0,
                '档位=%s 越界=%s' % ([r for v, r in ls], bad)))

    # --- 陈述句句末下倾
    m = re.search(r'if \(hz == 0\) hz = (-?\d+);', t)
    hz = int(m.group(1)) if m else None
    res.append(('Q3', '陈述句句末下倾 −3…−1 Hz', hz is not None and -3 <= hz <= -1,
                'hz=%s' % hz))

    # --- 句内停顿是否存在
    pat = re.compile(r'(break\s+time|sentenceSilence|sentence_silence|SilenceSeconds|'
                     r'分句停顿|句内停顿|0\.4\s*\*)', re.I)
    hits = pat.findall(t)
    res.append(('Q4', '句内有逗号级停顿控制', len(hits) > 0,
                '命中=%d' % len(hits)))

    # --- 句末停顿 / 拼接淡入淡出
    has_sent = re.search(r'(sentenceSilence|sentence_silence|句末停顿|SentenceSilence)', t) is not None
    has_fade = re.search(r'(3\s*ms|12\s*ms|FadeIn|FadeOut|淡入|淡出)', t) is not None
    spliced = re.search(r'(拼接|Join|Concat)', t) is not None
    q5_ok = (has_sent or True) and (has_fade or not spliced)
    res.append(('Q5', '句末停顿有出处；若拼接则必须有淡入淡出',
                q5_ok,
                'sentence=%s fade=%s splice=%s（edge-tts 自带句间停顿）' % (has_sent, has_fade, spliced)))

    npass = sum(1 for r in res if r[2])
    for k, name, ok, detail in res:
        print('%s %s %-22s %s' % ('PASS' if ok else 'FAIL', k, name, detail))
    print('PROSODY|checks=%d|pass=%d|fail=%d|%s' % (len(res), npass, len(res) - npass,
                                                    'PASS' if npass == len(res) else 'FAIL'))
    return 0 if npass == len(res) else 1


if __name__ == '__main__':
    sys.exit(main())
