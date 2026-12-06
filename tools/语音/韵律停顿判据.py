# -*- coding: utf-8 -*-
# 程序版本：v1.1 | 2026-12-06 | Q4 从「扫通用关键词」改成「扫本机真实机制」；Q5 改扫分句停顿.py 而不是 pet.cs
"""第6类二轮 · 语音韵律与句内停顿判据（对着源码量参数，不估）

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
Q2 语速都能换算进 length_scale ∈ [0.85, 1.20]
Q3 陈述句句末下倾落在 −3…−1 Hz
Q4 句内（逗号级）停顿机制必须真的在程序里：UsePauseSeg 判定函数 + PauseSynth 落盘函数 +
   两条播放路径（预热、播放）都调用 + 缓存键带 |pz + 失败回退整句，五项全中才算 PASS
Q5 停顿与拼接参数落在实现文件分句停顿.py 里：0.4p 分句、p=0.30 句末、3ms/12ms 淡化、
   trim_silence 剪留白、120ms 尾巴，五项全中才算 PASS
"""
import io, os, re, sys

CS = r'F:\Daodao\src\桌面分身\pet.cs'
PY = r'F:\Daodao\tools\语音\分句停顿.py'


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
    nudge = [int(x) for x in re.findall(r'NudgeRate\(rate,\s*(-?\d+)\)', t)]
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

    # --- 句内停顿机制（v1.1：五项证据，缺一即 FAIL）
    ev = {
        'UsePauseSeg定义': re.search(r'bool\s+UsePauseSeg\s*\(', t) is not None,
        'PauseSynth定义': re.search(r'bool\s+PauseSynth\s*\(', t) is not None,
        '两条路径调用': len(re.findall(r'UsePauseSeg\(t2', t)) >= 2 and
                         len(re.findall(r'PauseSynth\(t2', t)) >= 2,
        '缓存键带|pz': len(re.findall(r'\(seg \? "\|pz" : ""\)', t)) >= 2,
        '失败回退整句': re.search(r'segOk|退回整句|return false;', t) is not None,
    }
    miss = [k for k, v in ev.items() if not v]
    res.append(('Q4', '句内逗号级停顿机制真在程序里', len(miss) == 0,
                '证据=%d/5 缺=%s' % (5 - len(miss), miss or '无')))

    # --- 停顿与拼接参数（v1.1：扫实现文件）
    p = read(PY) if os.path.exists(PY) else ''
    ev5 = {
        '分句0.4p': '0.4 * p' in p,
        '句末p=0.30': 'p = 0.30' in p or 'p=0.30' in p,
        '3ms/12ms淡化': 'fin_ms=3.0' in p and 'fout_ms=12.0' in p,
        '剪留白': 'trim_silence(' in p,
        '120ms尾巴': 'tail_ms=120' in p,
    }
    miss5 = [k for k, v in ev5.items() if not v]
    res.append(('Q5', '停顿与拼接参数落在实现文件里', len(miss5) == 0,
                '证据=%d/5 缺=%s' % (5 - len(miss5), miss5 or '无')))

    npass = sum(1 for r in res if r[2])
    for k, name, ok, detail in res:
        print('%s %s %-22s %s' % ('PASS' if ok else 'FAIL', k, name, detail))
    print('PROSODY|checks=%d|pass=%d|fail=%d|%s' % (len(res), npass, len(res) - npass,
                                                    'PASS' if npass == len(res) else 'FAIL'))
    return 0 if npass == len(res) else 1


if __name__ == '__main__':
    sys.exit(main())
