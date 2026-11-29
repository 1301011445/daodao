# -*- coding: utf-8 -*-
# 程序版本：v0.2 | 2026-11-29 | 第37类 段间电平阶梯：S1-S6 六条判据（成品/试听都能评）
"""段间电平阶梯.py

口径：ITU-R BS.1770-4，3 秒窗、0.1 秒步进算短时 LUFS（ST）；段落块固定 8 秒（8 秒
是"一段"的最小可感单位，比按静音断句稳，1.5 秒的静音在 3 秒窗里切不出来）。

判据：
  S1 最响 8s 块比最静块至少高 1.0 LU（全曲别是死平线）
  S2 相邻 8s 块跳变不超过 4.0 LU（别一段一段突然砸下来）
  S3 最大 ST 不超过整曲 integrated + 8.0 LU（瞬时别离谱）
  S4 开头 10s 均值不超过最大 ST 减 3.0 LU（前奏留呼吸）
  S5 ST 的 P95 减 P10 至少 4.0 LU（整体动态够）
  S6 每个 8s 块内的 ST 标准差不超过 2.5 LU（块内别抖）

用法：python 段间电平阶梯.py <wav...> | --selftest
输出：同目录 段间电平阶梯.json（放在脚本目录），stdout 一行一首。
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import 响度体检  # noqa: E402

BLOCK = 8.0
ST_WIN = 3.0
ST_HOP = 0.1


def st_curve(x, fs):
    """短时 LUFS 曲线（K 加权后 3s 窗、0.1s 步进）。用 cumsum 差分取窗口，不做卷积。"""
    kw = 响度体检.k_weight(x, fs)
    e = kw ** 2
    cs = np.cumsum(np.concatenate([[0.0], e]))
    n = int(ST_WIN * fs)
    h = int(ST_HOP * fs)
    if len(e) < n:
        return np.array([-70.0]), np.array([0])
    starts = np.arange(0, len(e) - n + 1, h)
    seg = (cs[starts + n] - cs[starts]) / float(n)
    lufs = -0.691 + 10 * np.log10(np.maximum(seg, 1e-12))
    return lufs, starts / float(fs)


def block_rms(st, times, fs, block=BLOCK):
    """把 ST 曲线按 8 秒块聚合（用块内 ST 的均值当块电平）。"""
    if len(times) < 2:
        return [float(st[0])]
    out = []
    t_end = times[-1]
    t = 0.0
    while t + block <= t_end + 1e-6:
        m = (times >= t) & (times < t + block)
        if m.any():
            out.append(float(np.mean(st[m])))
        t += block
    return out


def judge(path):
    fs, data = 响度体检.read_wav(path)
    if data.shape[1] > 1:
        x = data.mean(axis=1)
    else:
        x = data[:, 0]
    st, times = st_curve(x, fs)
    kw = 响度体检.k_weight(x, fs).reshape(-1, 1)
    integ, _ = 响度体检.integrated_lufs(kw, fs)
    blocks = block_rms(st, times, fs)
    head = (times >= 0) & (times < 10.0)
    head10 = float(np.mean(st[head])) if head.any() else float(st[0])
    maxst = float(np.max(st))
    res = dict(file=os.path.basename(path), sec=round(len(x) / fs, 2),
               integrated=round(float(integ), 2), head10=round(head10, 2), max_st=round(maxst, 2),
               blocks=[round(b, 2) for b in blocks])
    ok = {}
    ok['S1'] = (max(blocks) - min(blocks)) >= 1.0 if len(blocks) > 1 else False
    ok['S2'] = all(abs(b - a) <= 4.0 for a, b in zip(blocks, blocks[1:]))
    ok['S3'] = (maxst - integ) <= 8.0
    ok['S4'] = (maxst - head10) >= 3.0
    p95, p10 = np.percentile(st, 95), np.percentile(st, 10)
    ok['S4_p95p10'] = None
    ok['S5'] = (p95 - p10) >= 4.0
    # 2026-11-29：8 秒块跨段边界时必然有一段陡坡（前奏→主歌正好落在一个块里），
    # 那不是 S6 想抓的"块内抖"。改成去趋势后的残差标准差：单调的台阶/斜坡
    # 被线性拟合吃掉，抽动/忽大忽小才留下残差。
    sds, skipped = [], 0
    for b0 in range(len(blocks)):
        t0 = b0 * BLOCK
        m = (times >= t0) & (times < t0 + BLOCK)
        if m.sum() <= 4:
            continue
        seg = st[m]
        fit = np.polyval(np.polyfit(np.arange(len(seg)), seg, 1), np.arange(len(seg)))
        sds.append(float(np.std(seg - fit)))
    ok['S6'] = (max(sds) <= 2.5) if sds else False
    res.update(judge={k: (bool(v) if v is not None else None) for k, v in ok.items()},
               p95=round(float(p95), 2), p10=round(float(p10), 2),
               s4_gap=round(maxst - head10, 2))
    res['S6_skipped'] = skipped
    res['PASS'] = all(v for k, v in ok.items() if k != 'S4_p95p10')
    res['FAIL'] = [k for k, v in ok.items() if k != 'S4_p95p10' and not v]
    return res


def selftest():
    """两个对照信号，只验 S4 的判别力（其它判据取决于信号设计，不在这里断言）：
    A 平线 32s（前奏和全曲一样响）→ S4 必须判 FAIL；
    B 前 12s 比后面低 6 dB        → S4 必须判 PASS。
    """
    import soundfile as sf
    fs = 44100
    t = np.arange(int(fs * 32)) / float(fs)
    tmp = os.path.join(HERE, '_selftest.wav')

    a = 0.2 * np.sin(2 * np.pi * 440 * t)
    sf.write(tmp, a.astype('float32'), fs)
    ra = judge(tmp)

    env = np.full(len(t), 0.1)
    env[12 * fs:] = 0.2
    r = fs * 2
    env[10 * fs:12 * fs] = 0.1 * (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, r)))
    b = env * np.sin(2 * np.pi * 440 * t)
    sf.write(tmp, b.astype('float32'), fs)
    rb = judge(tmp)
    os.remove(tmp)

    print('selftest A 平线   → S4差 %.2f LU，S4=%s（应 False）' % (ra['s4_gap'], ra['judge']['S4']))
    print('selftest B 前低6dB → S4差 %.2f LU，S4=%s（应 True）' % (rb['s4_gap'], rb['judge']['S4']))
    ok = (not ra['judge']['S4']) and ra['s4_gap'] < 1.0 and rb['judge']['S4']
    print('selftest %s' % ('PASS' if ok else 'FAIL'))
    return 0 if ok else 1


def main():
    if '--selftest' in sys.argv:
        return selftest()
    files = [a for a in sys.argv[1:] if os.path.exists(a)]
    out = []
    print('%-42s %7s %7s %7s %7s %6s  %s' % ('文件', '秒', 'integ', 'head10', 'maxST', 'S4差', '判定'))
    for f in files:
        r = judge(f)
        out.append(r)
        print('%-42s %7.2f %7.2f %7.2f %7.2f %6.2f  %s'
              % (r['file'], r['sec'], r['integrated'], r['head10'], r['max_st'], r['s4_gap'],
                 'PASS' if r['PASS'] else 'FAIL:' + ','.join(r['FAIL'])))
    json.dump(out, open(os.path.join(HERE, '段间电平阶梯.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('已写 %s' % os.path.join(HERE, '段间电平阶梯.json'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
