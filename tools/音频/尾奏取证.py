# -*- coding: utf-8 -*-
# 程序版本：v0.1 | 2026-12-01 | Q-199 取证：尾奏断崖是"同内容忽降"还是"编配换乐器"
"""尾奏取证.py

为什么要它：段间判据只说「8 秒掉 8 LU 太陡」，但没说这是渲染 bug 还是编配故意的
（尾奏换成纯钢琴/环境音本来就会掉 6-10 LU）。盲改会毁作品，所以先取证：
比较断崖前后两个 8 秒块的频带能量分布与频谱质心——同内容只是音量变了，三频带
比例基本不动；换了乐器/只剩人声，比例会明显偏。

用法：
  python 尾奏取证.py <wav> [...]
输出：断崖秒数、前块/后块的 低频(0-500Hz)/中频(500-2k)/高频(2k-8k) 能量占比、质心、判定
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import 响度体检 as loud  # noqa: E402


def band_ratios(x, fs):
    """返回 (低, 中, 高) 占全带能量的比例 + 频谱质心(Hz)。"""
    n = min(len(x), 1 << 16)
    seg = x[:n] * np.hanning(n)
    spec = np.abs(np.fft.rfft(seg))
    freqs = np.fft.rfftfreq(n, 1.0 / fs)
    p = spec ** 2
    tot = float(p.sum()) or 1.0
    lo = float(p[freqs < 500].sum()) / tot
    mid = float(p[(freqs >= 500) & (freqs < 2000)].sum()) / tot
    hi = float(p[freqs >= 2000].sum()) / tot
    cen = float((freqs * p).sum() / tot)
    return lo, mid, hi, cen


def analyze(path):
    fs, data = loud.read_wav(path)
    mono = data.mean(axis=1) if data.shape[1] > 1 else data[:, 0]
    dur = len(mono) / float(fs)
    blk = int(8 * fs)
    nb = int(dur // 8)
    levels = []
    for i in range(nb):
        seg = mono[i * blk:(i + 1) * blk]
        rms = float(np.sqrt(np.mean(seg ** 2)))
        levels.append(20 * np.log10(max(rms, 1e-9)))
    # 只在后半段找最大跌幅（尾奏区域）
    best_i, best_d = -1, 0.0
    for i in range(int(nb * 0.55), nb - 1):
        d = levels[i + 1] - levels[i]
        if d < best_d:
            best_i, best_d = i, d
    if best_i < 0:
        print('%s\n  后半段没有下跌台阶，无需取证' % os.path.basename(path))
        return
    t0, t1 = best_i * 8, (best_i + 2) * 8
    a = mono[int(t0 * fs):int((t0 + 8) * fs)]
    b = mono[int((t1 - 8) * fs):int(t1 * fs)]
    ra, rb = band_ratios(a, fs), band_ratios(b, fs)
    diffs = [abs(ra[k] - rb[k]) for k in range(3)]
    same = max(diffs) <= 0.10
    print('%s' % os.path.basename(path))
    print('  断崖 %d-%d 秒：%.2f → %.2f dB（跌 %.2f LU）' % (t0, t1, levels[best_i], levels[best_i + 1], best_d))
    print('  前块 低%.2f 中%.2f 高%.2f 质心%.0fHz' % ra)
    print('  后块 低%.2f 中%.2f 高%.2f 质心%.0fHz' % rb)
    print('  最大频带占比差 %.3f → %s' % (max(diffs), '同内容忽降（渲染/增益台阶）' if same else '编配换了东西（勿盲改）'))


def main():
    files = sys.argv[1:]
    if not files:
        print('用法：python 尾奏取证.py <wav> [...]')
        return 1
    for f in files:
        analyze(f)
    return 0


if __name__ == '__main__':
    sys.exit(main())
