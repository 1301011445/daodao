# -*- coding: utf-8 -*-
# 程序版本：v0.1 | 2026-11-29 | 段落电平：前奏/尾奏降档（第37类 S4 的落地实现）
"""段落电平.py

为什么：OpenUtau 链的前奏是"啦"哼鸣，渲染出来和副歌一样响（成品 0–8s −15.01 dB、
最响块 −14.32 dB，只差 0.69 dB），第37类 S4 判据要求开头 10 秒至少比最响段低 3 LU。
编配链（打工人歌.py）里有这条规则（前奏 RMS 比副歌低 8.0 dB，实测达标），
但 OpenUtau 链没搬过来 —— 本模块把这条规则补上。

用法（被 合成三分钟.py 调用）：
    import 段落电平
    spans = 段落电平.intro_tail_spans(ustx_path)      # [(0, 20.16), (163.61, 183.76)]
    段落电平.attenuate(acc, sr, spans, db=-4.5)
"""
import io

TICK_PER_BEAT = 480


def _load_ustx(path):
    import yaml
    with io.open(path, encoding='utf-8-sig') as f:
        return yaml.safe_load(f)


def intro_tail_spans(ustx_path, hum='啦'):
    """从 ustx 里推前奏/尾奏区间：前奏 = 第一个非哼鸣字之前，尾奏 = 最后一个非哼鸣字之后。
    返回 [(t0, t1), (t0, t1)]（秒）；任一段为 0 长度则省略。"""
    d = _load_ustx(ustx_path)
    bpm = float(d['bpm'])
    tick_s = 60.0 / (bpm * TICK_PER_BEAT)
    ns = []
    for vp in d.get('voice_parts', []):
        ns += vp.get('notes', [])
    if not ns:
        return []
    ns.sort(key=lambda z: z['position'])
    total = (ns[-1]['position'] + ns[-1]['duration']) * tick_s
    lyric = [n for n in ns if n.get('lyric') != hum]
    if not lyric:
        return []
    intro_end = lyric[0]['position'] * tick_s
    tail_start = (lyric[-1]['position'] + lyric[-1]['duration']) * tick_s
    spans = []
    if intro_end > 0.5:
        spans.append((0.0, intro_end))
    if total - tail_start > 0.5:
        spans.append((tail_start, total, ))
    return spans


def total_seconds(ustx_path, hum='啦'):
    """ustx 里所有音符的总时长（秒）。用来校验拼接结果是否对得上（防拼错歌）。"""
    d = _load_ustx(ustx_path)
    bpm = float(d['bpm'])
    tick_s = 60.0 / (bpm * TICK_PER_BEAT)
    ns = []
    for vp in d.get('voice_parts', []):
        ns += vp.get('notes', [])
    if not ns:
        return 0.0
    return (max(n['position'] + n['duration'] for n in ns)) * tick_s


def attenuate(x, sr, spans, db=-4.5, ramp=0.35):
    """把 spans 内的段落整体压低 db，边界用 ramp 秒余弦过渡。返回 (新数组, 实际压低 dB)。"""
    import numpy as np
    y = np.array(x, dtype='float64', copy=True)
    g_target = 10 ** (db / 20.0)
    n_ramp = max(1, int(ramp * sr))
    for sp in spans:
        t0, t1 = float(sp[0]), float(sp[1])
        i0 = max(0, int(t0 * sr))
        i1 = min(len(y), int(t1 * sr))
        if i1 - i0 < 2 * n_ramp:
            continue
        w = np.ones(i1 - i0)
        w[:n_ramp] = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, n_ramp))
        w[-n_ramp:] = 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, n_ramp))
        y[i0:i1] *= 1.0 - (1.0 - g_target) * w
    return y, db


if __name__ == '__main__':
    import sys
    print(intro_tail_spans(sys.argv[1]))
