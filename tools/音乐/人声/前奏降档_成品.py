# -*- coding: utf-8 -*-
# 程序版本：v0.1 | 2026-11-29 | 前奏降档_成品：对已混好的成品做前奏/尾奏降档，再拉回 -16 LUFS
"""前奏降档_成品.py

为什么是"对成品动手"而不是重跑 合成三分钟.py：
合成三分钟.py 用 mtime 排序取 `ds-*-depth0.60-steps20.wav`，Cache 里现在有 383 个
不同轮的渲染片段，重跑会拼出 240.47 秒的杂版（已回滚）。对成品做等量降档，
只改前奏/尾奏两段电平，其余一帧不动，最安全。

用法：python 前奏降档_成品.py <成品.wav> [--db -4.5] [--ustx ...]
"""
import argparse
import io
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, r"F:\Daodao\tools\音频")
import 段落电平  # noqa: E402
import 响度体检  # noqa: E402

DEFAULT_USTX = r"F:\Daodao\OpenUtau\shiyin_v17.ustx"
TARGET_LUFS = -16.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('wav')
    ap.add_argument('--db', type=float, default=-4.5)
    ap.add_argument('--ustx', default=DEFAULT_USTX)
    ap.add_argument('--out', default=None)
    a = ap.parse_args()

    x, sr = sf.read(a.wav, dtype='float64')
    if x.ndim > 1:
        x = x.mean(axis=1)
    spans = 段落电平.intro_tail_spans(a.ustx)
    print('前奏/尾奏区间：%s' % ['%.2f-%.2f' % (p[0], p[1]) for p in spans])
    y, gdb = 段落电平.attenuate(x, sr, spans, db=a.db)
    print('降档 %+.1f dB' % gdb)

    kw = 响度体检.k_weight(y, sr).reshape(-1, 1)
    lufs0, _ = 响度体检.integrated_lufs(kw, sr)
    gain = 10 ** ((TARGET_LUFS - lufs0) / 20.0)
    y = y * gain
    kw = 响度体检.k_weight(y, sr).reshape(-1, 1)
    lufs1, _ = 响度体检.integrated_lufs(kw, sr)
    tp = 响度体检.true_peak_db(y.reshape(-1, 1))[0]
    print('LUFS %.2f -> %.2f（增益 %+.2f dB）| true peak %.2f dBTP' % (lufs0, lufs1, 20 * np.log10(gain), tp))
    if tp > -1.0:
        y = y * 10 ** ((-1.05 - tp) / 20.0)
        print('超 -1 dBTP，再压 %.2f dB' % (-1.05 - tp))

    out = a.out or a.wav
    sf.write(out, y.astype('float32'), sr)
    print('写 %s' % out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
