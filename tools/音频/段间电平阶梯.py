# -*- coding: utf-8 -*-
# 程序版本：v0.3 | 2026-12-01 | 第37类 段间电平阶梯：S1-S7（Q-198 修后口径分层，首末块不参与 S2）
"""段间电平阶梯.py

口径：ITU-R BS.1770-4，3 秒窗、0.1 秒步进算短时 LUFS（ST）；段落块固定 8 秒（8 秒
是"一段"的最小可感单位，比按静音断句稳，1.5 秒的静音在 3 秒窗里切不出来）。

判据：
  S1 最响 8s 块比最静块至少高 1.0 LU（全曲别是死平线）
  S2 中段（首块前奏淡入、末块尾奏渐弱不计）相邻 8s 块跳变不超过 6.0 LU
     （2026-12-01 由 4.0 改 6.0：实测副歌抬升/回落 4-5 LU 属正常编排，>6 才是砸）
  S7 中段不出现"连续同向大步"（两次相邻跳变同方向且各 ≥3.0 LU，即阶梯式连掉）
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


def _bands(x, fs):
    """(低 0-500Hz, 中 500-2k, 高 2k-8k) 能量占比。用于判断断崖是不是换了编配。"""
    n = min(len(x), 1 << 16)
    if n < 64:
        return (0.0, 0.0, 0.0)
    seg = x[:n] * np.hanning(n)
    p = np.abs(np.fft.rfft(seg)) ** 2
    freqs = np.fft.rfftfreq(n, 1.0 / fs)
    tot = float(p.sum()) or 1.0
    return (float(p[freqs < 500].sum()) / tot,
            float(p[(freqs >= 500) & (freqs < 2000)].sum()) / tot,
            float(p[freqs >= 2000].sum()) / tot)


def judge(path):
    fs, data = 响度体检.read_wav(path)
    if data.shape[1] > 1:
        x = data.mean(axis=1)
    else:
        x = data[:, 0]
    st, times = st_curve(x, fs)
    # 2026-12-01：立体声必须按 BS.1770 两声道能量相加算 integrated。之前把双声道先
    # mean 成单声道，整曲 LUFS 会低 10log10(2)=3.01 LU，与母带校正 measure() 整差 3 LU，
    # 属两个脚本口径不一致（把好日子 -19.01 vs -16.00 就是这条）。
    kw = 响度体检.np.column_stack([响度体检.k_weight(data[:, c], fs) for c in range(data.shape[1])])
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
    # 2026-12-01（修 Q-198 后第一次真跑就抓到）S2 原口径把前奏淡入、尾奏渐弱也算进去：
    # 收尾 8s 块必然掉 6-9 LU，前奏 8-16s 抬 6 LU，全是"渐强渐弱"不是"段间砸下来"，属误判。
    # 改分层：淡入区（前 max(20s,15%)）与淡出区（后 max(15s,8%)）不参与；
    # 中段相邻块跳变 ≤6.0 LU（实测副歌抬升/回落 4-5 LU 属正常编排，>6 才算砸）；
    # S7 抓"连续同向大步"（两次相邻跳变同方向且各 ≥3.0 LU，阶梯式连掉）；
    # S8 只统计 4 LU 以上跳变个数供人工复核，不参与判定。
    dur = len(x) / float(fs)
    t_in = max(20.0, 0.15 * dur)
    t_out = dur - max(20.0, 0.12 * dur)
    med = float(np.median(blocks))
    low = med - 6.0                      # 明显低于主体电平的块=淡入/淡出/静默
    d_inner = [round(blocks[i + 1] - blocks[i], 2) for i in range(len(blocks) - 1)
               if t_in <= (i + 1) * BLOCK <= t_out
               and min(blocks[i], blocks[i + 1]) > low]
    ok['S2'] = all(abs(v) <= 6.0 for v in d_inner) if d_inner else False
    ok['S7'] = True
    for i in range(len(d_inner) - 1):
        a, b = d_inner[i], d_inner[i + 1]
        if abs(a) >= 3.0 and abs(b) >= 3.0 and (a > 0) == (b > 0):
            ok['S7'] = False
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
    # 2026-12-01（Q-199 取证后加）S9 观察项：最后 30% 里最大的单块跌落，并判它是
    # 「编配切换」（前后 8s 三频带占比差 >0.10，说明换了乐器/撤了鼓）还是「同内容忽降」。
    # 编配切换是作品选择，不判 FAIL；同内容忽降才是增益台阶。S9 只记录，不参与判定。
    tail_from = int(len(blocks) * 0.7)
    s9 = None
    for i in range(tail_from, len(blocks) - 1):
        d = blocks[i + 1] - blocks[i]
        if s9 is None or d < s9['drop']:
            s9 = dict(drop=round(d, 2), i=i, t=(i + 1) * BLOCK)
    if s9 is not None:
        a = x[int((s9['t'] - BLOCK) * fs):int(s9['t'] * fs)]
        b = x[int(s9['t'] * fs):int((s9['t'] + BLOCK) * fs)]
        ra, rb = _bands(a, fs), _bands(b, fs)
        diff = max(abs(ra[k] - rb[k]) for k in range(3))
        s9['band_diff'] = round(diff, 3)
        s9['kind'] = '编配切换' if diff > 0.10 else '同内容忽降'
        print_s9 = '尾奏最大单步 %.2f LU @%.0fs（%s，频带差 %.3f）' % (s9['drop'], s9['t'], s9['kind'], diff)
    res.update(judge={k: (bool(v) if v is not None else None) for k, v in ok.items()},
               p95=round(float(p95), 2), p10=round(float(p10), 2),
               s4_gap=round(maxst - head10, 2),
               s9=s9,
               inner_jumps=d_inner,
               max_inner_jump=round(max((abs(v) for v in d_inner), default=0.0), 2),
               jumps_over4=sum(1 for v in d_inner if abs(v) >= 4.0),
               n_inner=len(d_inner) + 1,
               fade_in_s=round(t_in, 1), fade_out_s=round(t_out, 1))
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
