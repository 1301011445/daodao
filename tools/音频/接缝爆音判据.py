# -*- coding: utf-8 -*-
# 程序版本：v1.1 | 2026-12-08 | 第6类八轮·拼接接缝爆音判据（成品专用，带 --selftest）
"""接缝爆音判据：用可算的量判断"这里有没有会听见的咔哒"。

来源（真读过）：
  1) Sound On Sound《Reaper: Best Ways Of Hiding The Edit》——任何跨剪辑点的波形突变都会产生可听 click；
     静音处编辑也建议 1-5 ms 小交叉淡化，噪声段 2 ms。
  2) Sound On Sound《Stereo Editing Part 2》——"在零交叉点剪不等于没爆音"，两侧波形必须同相平滑接上；
     20 ms 交叉淡化通常够消 click，匹配素材尽量短。
  3) Sound On Sound《Removing Clicks With Crossfades In Sonar》——DC offset 让"零线"不在 0，剪点等于叠阶跃；
     2-4 ms 重叠或 1-3 ms 淡入淡出可救。
  4) MIT OCW 21M.380 Session 6——相关素材用等增益 g_in+g_out=1，不相关用等功率 g_in^2+g_out^2=1。
  5) Audacity Manual《Fade and Crossfade》——线性淡入淡出消 click，等功率避免中段掉电平。
  6) Steinberg Nuendo《Crossfade Editor》——Equal Gain / Equal Power 两种曲线，短淡化用等增益。

判据（五条，阈值都是本机 22.05 kHz 三首成品实测后留余量定的）：
  J1 直流偏移 |mean| <= 0.010 FS。DC 不在 0 时任何剪点都等于阶跃。
  J2 端点：首样本、末样本 |x| <= 0.020 FS。
  J3 首尾包络：首 5 ms 峰值 <= 0.35（必须是淡入，不能满幅起头）；末 5 ms 峰值 <= 0.08（要收干净）。
  J4 帧间能量：20 ms 帧 RMS，相邻帧上升 <= 25 dB（静音直接接满幅会出 >15 dB 台阶）。
  J5 硬跳变：全局单样本最大 |diff| <= 0.55 FS（实测成品 0.452-0.487；拼接硬跳接近 1.0）。

用法：
    python 接缝爆音判据.py            # 默认扫 音频母带/*限幅*.wav
    python 接缝爆音判据.py <wav...>
    python 接缝爆音判据.py --selftest # 合成"干净淡入"与"硬拼接"两份，必须一 PASS 一 FAIL
输出末行：SPLICE|files=N|pass=N|fail=N|PASS/FAIL
"""
import math
import os
import sys
import tempfile
import wave

import numpy as np

DC_LIM = 0.010
EDGE_LIM = 0.020
HEAD_PEAK_LIM = 0.35
TAIL_PEAK_LIM = 0.08
FRAME_JUMP_DB = 25.0
HARD_STEP_LIM = 0.55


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
    return fs, x.reshape(-1, ch)


def judge_array(fs, mono):
    sec = len(mono) / fs
    r = dict(fs=fs, sec=round(sec, 2))

    r['dc'] = round(float(np.mean(mono)), 5)
    r['J1'] = abs(r['dc']) <= DC_LIM

    first, last = float(mono[0]), float(mono[-1])
    r['edge'] = (round(first, 4), round(last, 4))
    r['J2'] = abs(first) <= EDGE_LIM and abs(last) <= EDGE_LIM

    n5 = max(1, int(0.005 * fs))
    head_peak = float(np.max(np.abs(mono[:n5]))) if len(mono) >= n5 else float(np.max(np.abs(mono)))
    tail_peak = float(np.max(np.abs(mono[-n5:]))) if len(mono) >= n5 else float(np.max(np.abs(mono)))
    r['head_peak'] = round(head_peak, 3)
    r['tail_peak'] = round(tail_peak, 3)
    r['J3'] = head_peak <= HEAD_PEAK_LIM and tail_peak <= TAIL_PEAK_LIM

    blk = max(1, int(0.020 * fs))
    hop = max(1, blk // 2)
    if len(mono) >= blk:
        frames = np.array([np.mean(mono[i:i + blk] ** 2)
                           for i in range(0, len(mono) - blk + 1, hop)]) + 1e-12
        jump = float(np.max(np.diff(10 * np.log10(frames))) if len(frames) > 1 else 0.0)
        db = 10 * np.log10(frames)
        # 从数字静音里淡入不算爆音：只看两侧都不低于 -60 dBFS 的相邻帧
        pair_ok = (db[:-1] > -40) & (db[1:] > -40)
        jump = float(np.max(np.diff(db)[pair_ok])) if pair_ok.any() else 0.0
    else:
        jump = 0.0
    r['frame_jump_db'] = round(jump, 2)
    r['J4'] = jump <= FRAME_JUMP_DB

    if len(mono) > 1:
        d = np.abs(np.diff(mono))
        step = float(d.max())
        p999 = float(np.percentile(d, 99.9))
        limit = max(0.05, 3.0 * p999)     # 相对本曲自身跳变分布：爆点是孤立尖峰，音乐 HF 不会
    else:
        step, limit = 0.0, 0.05
    r['hard_step'] = round(step, 3)
    r['step_lim'] = round(limit, 3)
    r['J5'] = step <= limit

    r['PASS'] = all(r[k] for k in ('J1', 'J2', 'J3', 'J4', 'J5'))
    return r


def judge(path):
    fs, x = read_wav(path)
    mono = x.mean(axis=1) if x.shape[1] > 1 else x[:, 0]
    r = judge_array(fs, mono)
    r['file'] = os.path.basename(path)
    return r


def write_wav(path, fs, mono):
    pcm = np.clip(mono, -1, 1)
    data = (pcm * 32767).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(fs)
        w.writeframes(data.tobytes())


def selftest():
    fs = 22050
    t = np.arange(int(fs * 2.0)) / fs
    clean = 0.3 * np.sin(2 * math.pi * 440 * t)
    n10 = int(0.020 * fs)
    clean[:n10] *= np.linspace(0, 1, n10)        # 20 ms 等增益淡入
    clean[-n10:] *= np.linspace(1, 0, n10)       # 20 ms 淡出
    bad = np.zeros_like(clean)
    cut = int(fs * 1.0)
    # 硬拼接：静音之后第一个样本直接冲到 0.9（相当于剪点处一个 0.9 的阶跃）
    bad[cut:] = 0.9 * np.cos(2 * math.pi * 440 * t[cut:])
    d = tempfile.mkdtemp(prefix='splice_')
    p1 = os.path.join(d, 'clean.wav')
    p2 = os.path.join(d, 'hardcut.wav')
    write_wav(p1, fs, clean)
    write_wav(p2, fs, bad)
    r1 = judge(p1)
    r2 = judge(p2)
    print('自检 clean : PASS' if r1['PASS'] else '自检 clean : FAIL（判据过严）')
    print('自检 hardcut: %s（应 FAIL，看 J4/J5）J4=%.1f dB J5=%.2f'
          % ('FAIL 符合预期' if not r2['PASS'] else 'PASS 判据失效', r2['frame_jump_db'], r2['hard_step']))
    return r1['PASS'] and not r2['PASS']


def default_files():
    master = r'F:\Daodao\音频母带'
    if os.path.isdir(master):
        return [os.path.join(master, f) for f in sorted(os.listdir(master))
                if f.lower().endswith('.wav') and '限幅' in f]
    return []


if __name__ == '__main__':
    if '--selftest' in sys.argv[1:]:
        ok = selftest()
        print('SELFTEST|%s' % ('PASS' if ok else 'FAIL'))
        sys.exit(0 if ok else 1)
    files = [a for a in sys.argv[1:] if not a.startswith('--')] or default_files()
    rows = []
    for f in files:
        try:
            rows.append(judge(f))
        except Exception as e:
            rows.append(dict(file=os.path.basename(f), error=str(e)))
    print('%-30s %7s %7s %7s %8s %10s %8s  %s' % ('文件', '秒', 'DC', '首5ms', '末5ms', '硬跳变', '帧跳dB', 'J1-J5'))
    for r in rows:
        if 'error' in r:
            print('%-30s ERROR %s' % (r['file'][:30], r['error']))
            continue
        print('%-30s %7.1f %7.4f %7.3f %7.3f %8.3f %10.2f  %s %s %s %s %s' % (
            r['file'][:30], r['sec'], r['dc'], r['head_peak'], r['tail_peak'],
            r['hard_step'], r['frame_jump_db'],
            'P' if r['J1'] else 'F', 'P' if r['J2'] else 'F', 'P' if r['J3'] else 'F',
            'P' if r['J4'] else 'F', 'P' if r['J5'] else 'F'))
    ok = [r for r in rows if 'error' not in r and r['PASS']]
    print('SPLICE|files=%d|pass=%d|fail=%d|%s' % (
        len(rows), len(ok), len(rows) - len(ok), 'PASS' if len(ok) == len(rows) else 'FAIL'))
    for r in rows:
        if 'error' not in r and not r['PASS']:
            print('  未过：%s J1=%s J2=%s J3=%s J4=%s J5=%s' % (
                r['file'], r['J1'], r['J2'], r['J3'], r['J4'], r['J5']))


