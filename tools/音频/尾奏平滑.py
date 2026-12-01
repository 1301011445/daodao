# -*- coding: utf-8 -*-
# 程序版本：v0.1 | 2026-12-01 | Q-199 尾奏台阶平滑：把"一步掉 8 LU"摊成 16 秒线性渐弱
"""尾奏平滑.py

为什么要它：尾奏收尾如果是"同内容突然掉 8 LU"，听感是信号断了、掉两下，不是渐弱。
取证脚本（尾奏取证.py）先判断断崖前后频带占比是否一致：一致=增益台阶（可平滑），
差异>0.10=编配换了乐器（不许盲改）。

做法：在断崖前 8 秒到断崖点之间，把增益从 0 dB 线性降到断崖后的电平差，等于把
台阶摊成斜坡；断崖点之后不动，整曲长度不变、内容不变。

用法：
  python 尾奏平滑.py <wav> [--apply]
  不加 --apply 只输出诊断（断崖秒数、前后电平、是否同内容、建议增益），不写文件
  加 --apply 写 <原文件名>_尾奏平滑.wav（不动原文件）
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import 响度体检 as loud  # noqa: E402
import 尾奏取证 as probe  # noqa: E402

RAMP_S = 8.0          # 斜坡长度（秒）
SCAN_STEP = 0.25      # 断崖定位步长（秒）
MIN_STEP_LU = 4.0     # 小于这个不算断崖


def envelope_db(mono, fs):
    hop = int(SCAN_STEP * fs)
    n = len(mono) // hop
    rms = np.array([np.sqrt(np.mean(mono[i * hop:(i + 1) * hop] ** 2)) for i in range(n)])
    return 20 * np.log10(np.maximum(rms, 1e-9)), hop


def find_step(path):
    fs, data = loud.read_wav(path)
    mono = data.mean(axis=1) if data.shape[1] > 1 else data[:, 0]
    dur = len(mono) / float(fs)
    env, hop = envelope_db(mono, fs)
    win = int(round(2.0 / SCAN_STEP))          # 用前 2 秒均值对后 2 秒均值，抗单块抖动
    best_t, best_d = None, 0.0
    for i in range(int(dur * 0.5), len(env) - win - win):
        a = float(np.mean(env[i:i + win]))
        b = float(np.mean(env[i + win:i + 2 * win]))
        if a - b > best_d:
            best_t, best_d = i * SCAN_STEP, a - b
    return dict(path=path, fs=fs, data=data, mono=mono, dur=dur,
                t=best_t, drop=best_d, hop=hop)


def same_content(m, t, fs, mono):
    """12 秒跨度、1 秒窗 0.5 秒步进取平均频带占比再比。
    2026-12-01：单窗对窗对齐太敏感（同一点 8s 窗差 0.17、12s 平均差 0.03 都出现过），
    改多窗平均才稳；阈值 0.10。"""
    hop = int(0.5 * fs)
    win = int(1.0 * fs)
    out = []
    for start in (t - 12.0, t):
        acc = np.zeros(3)
        cnt = 0
        i = int(start * fs)
        while i + win < int((start + 12.0) * fs) and i + win < len(mono):
            seg = mono[i:i + win] * np.hanning(win)
            p = np.abs(np.fft.rfft(seg)) ** 2
            freqs = np.fft.rfftfreq(win, 1.0 / fs)
            tot = float(p.sum()) or 1.0
            acc += [p[freqs < 500].sum() / tot,
                    p[(freqs >= 500) & (freqs < 2000)].sum() / tot,
                    p[freqs >= 2000].sum() / tot]
            cnt += 1
            i += hop
        out.append(acc / max(cnt, 1))
    return max(abs(out[0][k] - out[1][k]) for k in range(3))


def smooth(m, apply=False):
    t, drop, fs = m['t'], m['drop'], m['fs']
    if t is None or drop < MIN_STEP_LU:
        print('%s\n  没找到 ≥%.1f LU 的断崖（最大 %.2f LU），不用平滑'
              % (os.path.basename(m['path']), MIN_STEP_LU, drop))
        return False
    diff = same_content(m, t, fs, m['mono'])
    tag = '同内容（可平滑）' if diff <= 0.10 else '编配换了东西（不许盲改）'
    print('%s\n  断崖 %.2f 秒，跌 %.2f LU，频带差 %.3f → %s'
          % (os.path.basename(m['path']), t, drop, diff, tag))
    if diff > 0.10:
        return False
    data = m['data'].astype(np.float64).copy()
    t0 = max(0.0, t - RAMP_S)
    n0, n1 = int(t0 * fs), int(t * fs)
    env = np.linspace(0.0, -drop, n1 - n0)          # dB
    gain = 10 ** (env / 20.0)
    data[n0:n1] = data[n0:n1] * gain[:, None]
    print('  已把 %.1f-%.1f 秒按 0 → %.2f dB 线性摊平' % (t0, t, -drop))
    if not apply:
        print('  未写文件（加 --apply 才写）')
        return True
    out = os.path.splitext(m['path'])[0] + '_尾奏平滑.wav'
    loud.write_wav(out, fs, np.clip(data, -1.0, 1.0), loud) if hasattr(loud, 'write_wav') else write_wav(out, fs, data)
    print('  已写 %s' % out)
    return True


def write_wav(path, fs, data):
    import wave
    clip = np.clip(data, -1.0, 1.0)
    pcm = (clip * 32767.0).astype('<i2').tobytes()
    w = wave.open(path, 'wb')
    w.setnchannels(data.shape[1]); w.setsampwidth(2); w.setframerate(fs)
    w.writeframes(pcm); w.close()


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    apply = '--apply' in sys.argv
    if not args:
        print('用法：python 尾奏平滑.py <wav> [--apply]')
        return 1
    for p in args:
        smooth(find_step(p), apply)
    return 0


if __name__ == '__main__':
    sys.exit(main())
