# -*- coding: utf-8 -*-
"""Q-199 复测：把好日子 160s 台阶前后用"多窗平均"频带占比判同内容还是换编配。"""
import os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import 响度体检 as loud


def avg_bands(mono, fs, t0, t1, win=1.0, hop=0.5):
    n = int(win * fs)
    acc = np.zeros(3)
    cnt = 0
    t = t0
    while t + win <= t1:
        seg = mono[int(t * fs):int(t * fs) + n] * np.hanning(n)
        p = np.abs(np.fft.rfft(seg)) ** 2
        freqs = np.fft.rfftfreq(n, 1.0 / fs)
        tot = float(p.sum()) or 1.0
        acc += [p[freqs < 500].sum() / tot,
                p[(freqs >= 500) & (freqs < 2000)].sum() / tot,
                p[freqs >= 2000].sum() / tot]
        cnt += 1
        t += hop
    return acc / max(cnt, 1), cnt


for f, seam in [('把好日子扛在肩上_母带.wav', 160.0), ('把好日子扛在肩上_母带.wav', 161.0),
                ('归途的月光_母带.wav', 152.0), ('少年模样_母带.wav', 176.0)]:
    p = os.path.join(r'F:\Daodao\音频母带', f)
    fs, data = loud.read_wav(p)
    mono = data.mean(axis=1) if data.shape[1] > 1 else data[:, 0]
    ra, na = avg_bands(mono, fs, seam - 12, seam)
    rb, nb = avg_bands(mono, fs, seam, seam + 12)
    d = max(abs(ra[k] - rb[k]) for k in range(3))
    print('%s @%.0fs  前(%.2f/%.2f/%.2f, %d窗) 后(%.2f/%.2f/%.2f, %d窗) 差 %.3f → %s'
          % (f, seam, ra[0], ra[1], ra[2], na, rb[0], rb[1], rb[2], nb, d,
             '编配切换' if d > 0.10 else '同内容忽降'))
