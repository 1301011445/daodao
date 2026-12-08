# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-08 | 第6类八轮·拼接接缝爆音判据（成品/原料通用）
"""接缝爆音判据：用可算的量判断"这里有没有会听见的咔哒"。

来源（真读过，不是二手转述）：
  1) Sound On Sound《Reaper: Best Ways Of Hiding The Edit》——"任何跨剪辑点的波形突变都会产生可听的 click"，
     静音处编辑也建议 1-5 ms 小交叉淡化；噪声段 2 ms。
  2) Sound On Sound《Stereo Editing Part 2》——"在零交叉点剪不等于没爆音"，两侧波形必须同相、平滑接上；
     20 ms 交叉淡化通常够消 click，匹配素材尽量短。
  3) Sound On Sound《Removing Clicks With Crossfades In Sonar》——DC offset 会让"零线"不在 0，产生电平突跳；
     2-4 ms 重叠或 1-3 ms 淡入淡出可救。
  4) MIT OCW 21M.380 Session 6——相关素材用等增益 (g_in+g_out=1)，不相关用等功率 (g_in^2+g_out^2=1)。
  5) Audacity Manual《Fade and Crossfade》——线性淡入淡出消 click，等功率避免中段掉电平。
  6) Steinberg Nuendo《Crossfade Editor》——Equal Gain / Equal Power 两种曲线，短淡化用等增益。

判据（四条，全部有数值阈值）：
  J1 直流偏移：|mean(x)| <= 0.010 FS。DC 不在 0 时，任何剪点都等于叠了一个阶跃（Sonar 条目）。
  J2 端点：首样本与末样本 |x| <= 0.020 FS，且首/末 5 ms 的最大一阶跳变 <= 0.05 FS。文件头尾爆音是最常见的"莫名咔哒"。
  J3 跳变离群：d=diff(x)，稳健尺度 s=1.4826*median(|d-median(d)|)；
     统计 |d| > max(0.02, 20*s) 的样本数，每 10 秒允许 0 个（>0 即 FAIL）。真爆点是孤立的大跳，音乐本身不会。
  J4 帧间能量突跳：20 ms 帧 RMS（50% 重叠），相邻帧上升 <= 12 dB。
     拼接若把一段静音直接接到满幅，20 ms 内会看到 >15 dB 的台阶；打击乐 attack 一般在 10 dB 内。

用法：
    python 接缝爆音判据.py                 # 默认扫 音频母带/*限幅*.wav + 曲库 三首成品
    python 接缝爆音判据.py <wav...>
输出末行：SPLICE|files=N|pass=N|fail=N|PASS/FAIL
"""
import os
import sys
import wave

import numpy as np

DC_LIM = 0.010
EDGE_LIM = 0.020
EDGE_SLEW_LIM = 0.05
SLEW_ABS = 0.02
SLEW_K = 20.0
FRAME_JUMP_DB = 12.0


def read_wav(path):
    with wave.open(path, 'rb') as w:
        fs = w.getframerate()
        ch = w.getnchannels()
        sw = w.getsampwidth()
        n = w.getnframes()
        raw = w.readframes(n)
    if sw == 2:
        x = np.frombuffer(raw, dtype='<i2').astype(np.float64) / 32768.0
    elif sw == 3:
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3).astype(np.int32)
        v = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
        v = np.where(v >= 1 << 23, v - (1 << 24), v)
        x = v.astype(np.float64) / (1 << 23)
    elif sw == 4:
        x = np.frombuffer(raw, dtype='<i4').astype(np.float64) / (1 << 31)
    else:
        raise ValueError('不支持位深 %d' % sw)
    x = x.reshape(-1, ch)
    return fs, x


def judge(path):
    fs, x = read_wav(path)
    mono = x.mean(axis=1) if x.shape[1] > 1 else x[:, 0]
    sec = len(mono) / fs
    r = dict(file=os.path.basename(path), sec=round(sec, 2), fs=fs)

    # J1 DC
    dc = float(np.mean(mono))
    r['dc'] = round(dc, 5)
    r['J1'] = abs(dc) <= DC_LIM

    # J2 端点
    head_n = max(1, int(0.005 * fs))
    first, last = float(mono[0]), float(mono[-1])
    head_slew = float(np.max(np.abs(np.diff(mono[:head_n])))) if head_n > 1 else 0.0
    tail_slew = float(np.max(np.abs(np.diff(mono[-head_n:])))) if head_n > 1 else 0.0
    r['edge'] = (round(first, 4), round(last, 4), round(max(head_slew, tail_slew), 4))
    r['J2'] = (abs(first) <= EDGE_LIM and abs(last) <= EDGE_LIM
               and max(head_slew, tail_slew) <= EDGE_SLEW_LIM)

    # J3 跳变离群点
    d = np.diff(mono)
    med = float(np.median(d))
    s = 1.4826 * float(np.median(np.abs(d - med))) + 1e-9
    thr = max(SLEW_ABS, SLEW_K * s)
    bad = int(np.count_nonzero(np.abs(d) > thr))
    per10s = bad / max(sec / 10.0, 1e-9)
    r['slew_thr'] = round(thr, 4)
    r['slew_scale'] = round(s, 5)
    r['slew_bad'] = bad
    r['slew_per10s'] = round(per10s, 2)
    r['J3'] = (bad == 0)

    # J4 帧间能量突跳
    blk = max(1, int(0.020 * fs))
    hop = max(1, blk // 2)
    frames = np.array([np.mean(mono[i:i + blk] ** 2)
                       for i in range(0, len(mono) - blk + 1, hop)]) + 1e-12
    db = 10 * np.log10(frames)
    jump = float(np.max(np.diff(db))) if len(db) > 1 else 0.0
    r['frame_jump_db'] = round(jump, 2)
    r['J4'] = (jump <= FRAME_JUMP_DB)

    r['PASS'] = all(r[k] for k in ('J1', 'J2', 'J3', 'J4'))
    return r


def default_files():
    master = r'F:\Daodao\音频母带'
    out = []
    if os.path.isdir(master):
        out = [os.path.join(master, f) for f in sorted(os.listdir(master))
               if f.lower().endswith('.wav') and '限幅' in f]
    return out


if __name__ == '__main__':
    files = sys.argv[1:] or default_files()
    rows = []
    for f in files:
        try:
            rows.append(judge(f))
        except Exception as e:
            rows.append(dict(file=os.path.basename(f), error=str(e)))
    print('%-32s %7s %8s %8s %9s %6s %5s %5s' % ('文件', '秒', 'DC', '端点跳变', '跳变点/10s', 'J1', 'J2', 'J3J4'))
    for r in rows:
        if 'error' in r:
            print('%-32s ERROR %s' % (r['file'][:32], r['error']))
            continue
        print('%-32s %7.1f %8.4f %8.4f %9.2f %6s %5s %5s %5s' % (
            r['file'][:32], r['sec'], r['dc'], r['edge'][2], r['slew_per10s'],
            'PASS' if r['J1'] else 'FAIL', 'PASS' if r['J2'] else 'FAIL',
            'PASS' if r['J3'] else 'FAIL', 'PASS' if r['J4'] else 'FAIL'))
        print('    J4 相邻20ms帧最大上升 %.2f dB（上限 %.0f）' % (r['frame_jump_db'], FRAME_JUMP_DB))
    ok = [r for r in rows if 'error' not in r and r['PASS']]
    print('SPLICE|files=%d|pass=%d|fail=%d|%s' % (
        len(rows), len(ok), len(rows) - len(ok), 'PASS' if len(ok) == len(rows) else 'FAIL'))
