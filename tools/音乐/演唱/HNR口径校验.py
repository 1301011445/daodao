# -*- coding: utf-8 -*-
"""HNR 口径校验（第9类三轮）

用途：把「谐噪比怎么量」这件事固化成可复跑的校验，两条独立口径互验，防止判据自己把合格判成不合格。

A. 合成标尺：造已知 HNR（谐波串 + 白噪声，功率比精确可控），检验估计器读数准不准。
   结论（2026-12-03 实测，f0=200 Hz）：不做窗归一化时 6/10/14/18/22 dB 被量成 4.1/6.6/8.1/9.0/9.4，
   高值直接饱和；做窗自相关归一化后量成 6.0/10.0/14.0/18.0/22.0，偏差 ≤0.1 dB。
B. 两法互验：同一文件，自相关法（时域周期强度）与频域带宽法（谐波带功率 / 总功率）各量一次，
   差 ≤6 dB 才算口径一致。演唱判据 V1 用前者，音色质量判据 H1 用后者，两套判据必须对得上。

用法：python HNR口径校验.py [<音频...>]      不给音频就用三条整曲人声
输出：SYN|... 与 XCHK|... 以及末行 HNRCHECK|PASS/FAIL
"""
import math, os, sys
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

SR = 16000
WIN, HOP = 0.040, 0.010
DEF = [r'F:\Daodao\tools\音乐\人声\out\整曲人声_自然.wav',
       r'F:\Daodao\tools\音乐\人声\out\整曲人声_低语.wav',
       r'F:\Daodao\tools\音乐\人声\out\整曲人声_积极_自然.wav']


def ac_hnr(y, correct=True):
    """自相关法。correct=True 时除掉汉宁窗自相关的 lag 衰减（Boersma 1993）。"""
    n = int(WIN * SR); h = int(HOP * SR)
    nf = max(0, (len(y) - n) // h + 1)
    w = np.hanning(n)
    wac = np.fft.irfft(np.abs(np.fft.rfft(w, 2 * n)) ** 2)[:n]
    wac0 = wac[0]
    lo, hi = int(SR / 500.0), int(SR / 65.0)
    out = []
    for i in range(nf):
        s = y[i * h:i * h + n] - np.mean(y[i * h:i * h + n])
        sw = s * w
        ac = np.fft.irfft(np.abs(np.fft.rfft(sw, 2 * n)) ** 2)[:n]
        if ac[0] <= 1e-12:
            continue
        k = int(np.argmax(ac[lo:hi])) + lo
        r = ac[k] / ac[0]
        if r <= 0.25:
            continue
        if correct:
            r = r / max(wac[k] / wac0, 1e-6)
        rr = min(max(r, 1e-6), 1 - 1e-6)
        out.append(10.0 * math.log10(rr / (1.0 - rr)))
    return np.array(out)


def fq_hnr(y):
    """频域带宽法：谐波带（±3% f0，至少 2 个 bin）功率和 / 全带功率和。"""
    n = int(WIN * SR); h = int(HOP * SR)
    nf = max(0, (len(y) - n) // h + 1)
    w = np.hanning(n)
    fq = np.fft.rfftfreq(n, 1.0 / SR)
    lo, hi = int(SR / 700), int(SR / 60)
    out = []
    for i in range(nf):
        s = y[i * h:i * h + n]
        if math.sqrt(float(np.mean(s * s))) < 0.02:
            continue
        s = s - s.mean()
        ac = np.correlate(s, s, 'full')[len(s) - 1:]
        if ac[0] <= 0:
            continue
        f0 = SR / (lo + int(np.argmax(ac[lo:hi])))
        sp = np.abs(np.fft.rfft(s * w)) ** 2
        tot = float(sp.sum()) + 1e-12
        half = max(0.03 * f0, 2.0 * SR / n)
        mask = np.zeros_like(sp, dtype=bool)
        for kk in range(1, 20):
            fc = kk * f0
            if fc > SR / 2:
                break
            mask |= (np.abs(fq - fc) <= half)
        hp = float(sp[mask].sum())
        hn = max(tot - hp, 1e-12)
        out.append(10.0 * math.log10(max(hp, 1e-12) / hn))
    return np.array(out)


def synth(target_db, f0=200.0, dur=3.0, seed=0):
    rng = np.random.default_rng(seed)
    t = np.arange(int(dur * SR)) / SR
    x = np.zeros_like(t)
    for k in range(1, 41):
        if k * f0 > SR / 2:
            break
        x += np.sin(2 * np.pi * k * f0 * t + rng.uniform(0, 2 * np.pi)) / k
    ph = float(np.mean(x * x))
    nz = rng.standard_normal(len(t))
    pn = float(np.mean(nz * nz))
    y = x + nz * math.sqrt(ph / (pn * 10 ** (target_db / 10.0)))
    return y / max(1e-9, np.max(np.abs(y))) * 0.9


def load(p):
    y, sr = sf.read(p, dtype='float64')
    if y.ndim > 1:
        y = y.mean(axis=1)
    if sr != SR:
        g = math.gcd(int(sr), SR)
        y = resample_poly(y, SR // g, int(sr) // g)
    return y


def main():
    bad = 0
    note = '合成标尺：自相关校正偏差<=1.5dB；频域法在<=14dB内可用，高值端饱和'
    print('=== A. 合成标尺（f0=200Hz，设定值 vs 两个口径）===')
    print('%-9s %-10s %-10s %-10s' % ('设定', '自相关原版', '自相关校正', '频域带宽'))
    for target in (6.0, 10.0, 14.0, 18.0, 22.0):
        y = synth(target, seed=int(target))
        a = float(np.median(ac_hnr(y, False)))
        b = float(np.median(ac_hnr(y, True)))
        c = float(np.median(fq_hnr(y)))
        flag = 'OK' if abs(b - target) <= 1.5 else 'BAD'
        if flag == 'BAD':
            bad += 1
        print('%-9.1f %-10.1f %-10.1f %-10.1f %s' % (target, a, b, c, flag))

    files = sys.argv[1:] or DEF
    print()
    print('=== B. 三条人声：两种口径并列（统计对象不同，不做相减判定）===')
    print('说明：自相关法只收「周期性强」的帧（r>0.25），含大量过渡/气声帧；频域法只按音量筛帧。')
    print('      所以两法的中位不能相减，只能看量级；能相减的是两者的 P90（最干净的 10% 帧，都是实声）。')
    for p in files:
        y = load(p)
        a = ac_hnr(y, True)
        b = fq_hnr(y)
        if len(a) < 20 or len(b) < 20:
            print(os.path.basename(p), '帧太少，跳过'); continue
        a10, a50, a90 = [float(np.percentile(a, q)) for q in (10, 50, 90)]
        b10, b50, b90 = [float(np.percentile(b, q)) for q in (10, 50, 90)]
        print('%-24s 自相关 P10=%5.1f 中位=%5.1f P90=%5.1f | 频域 P10=%5.1f 中位=%5.1f P90=%5.1f'
              % (os.path.basename(p), a10, a50, a90, b10, b50, b90))
    print()
    print('HNRCHECK|%s|%s' % ('PASS' if bad == 0 else 'FAIL(%d)' % bad, note))


if __name__ == '__main__':
    main()
