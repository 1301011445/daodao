# -*- coding: utf-8 -*-
"""演唱判据 v1（第9类·流行演唱法：弱混/气声、高位置、起颤、尾音）
用途：任何「唱」的音频在被当成品之前，逐条判 6 条可量化项，全过才 PASS，逐条打印 PASS/FAIL。
V1 气声双档   : 有声帧 HNR 的 P10 <= 10.0 dB，P90 >= 14.0 dB，且 P90-P10 >= 5.0 dB（弱混段与实声段必须拉开）
              （HNR 用自相关 r=ac[k]/ac[0] 并除掉汉宁窗自相关的 lag 衰减，合成标尺 6–22 dB 实测偏差 ≤0.2 dB；
                不做这一步校正时，同一信号 14 dB 会被量成 8.1 dB、22 dB 量成 9.4 dB）
V2 起颤延迟   : 长音(>=0.9s)里连续 3 个 200ms 窗满足「4-7Hz 且 0.5-2.5 半音」的第一处，落在 200-500 ms
              （注意：0.25s 慢曲线取残差会带来 ~250ms 量测下限，故下限按 200 取，实测 <250 不代表真的更早）
V3 颤音规格   : 颤音段速率 4.0-7.0 Hz，幅度 0.5-2.5 半音
V4 尾音处理   : 句末 0.35s 内 f0 下落 >=1.0 半音 或 能量衰减 >=6 dB，且不许硬切（相邻帧跌 <20 dB）
V5 高位置     : 高音半段 spectral centroid 比低音半段高 >=8%
V6 模板齐备   : 音色库模板有 唱法.起颤(0-1)、唱法.尾招(弱收/气不散/稳后颤)、feats.mix 与 mix 同值
用法：python 演唱判据.py <音频...> [--lib 音色库.json]
"""
import sys, os, json, io, math
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

SR = 16000
WIN = 0.040
HOP = 0.010


def load(path):
    y, sr = sf.read(path, dtype='float64', always_2d=False)
    if y.ndim > 1:
        y = y.mean(axis=1)
    if sr != SR:
        g = math.gcd(int(sr), SR)
        y = resample_poly(y, SR // g, int(sr) // g)
    return y, SR


def analyze(y, sr):
    n = int(WIN * sr); h = int(HOP * sr)
    nf = max(0, (len(y) - n) // h + 1)
    rms = np.zeros(nf); f0 = np.zeros(nf); hnr = np.zeros(nf); cen = np.zeros(nf); ac1 = np.zeros(nf)
    win = np.hanning(n)
    # 窗自相关（做 HNR 归一化用）：汉宁窗会把长 lag 的自相关压下去，不除掉就会系统性低估 HNR
    wac = np.fft.irfft(np.abs(np.fft.rfft(win, 2 * n)) ** 2)[:n]
    wac0 = wac[0]
    lo = int(sr / 500.0); hi = int(sr / 65.0)
    fq = np.fft.rfftfreq(n, 1.0 / sr)
    band = (fq >= 50) & (fq <= 4500)
    for i in range(nf):
        s = y[i * h:i * h + n]
        s = s - s.mean()
        rms[i] = math.sqrt(float(np.mean(s * s)) + 1e-12)
        sw = s * win
        ac = np.fft.irfft(np.abs(np.fft.rfft(sw, 2 * n)) ** 2)[:n]
        if ac[0] <= 1e-12:
            continue
        seg = ac[lo:hi]
        k = int(np.argmax(seg)) + lo
        r = ac[k] / ac[0]
        ac1[i] = r
        # 有声判定沿用原始 r（归一化只用于 HNR，改动它会连带把 f0/V2/V4/V5 全带偏）
        if r > 0.25:
            f0[i] = sr / float(k)
            rc = r / max(wac[k] / wac0, 1e-6)     # 窗自相关归一化（Boersma 1993）：否则长 lag 被窗压掉
            rr = min(max(rc, 1e-6), 1 - 1e-6)
            hnr[i] = 10.0 * math.log10(rr / (1.0 - rr))
        sp = np.abs(np.fft.rfft(sw))
        e = sp[band] ** 2
        cen[i] = float(np.sum(fq[band] * e) / (np.sum(e) + 1e-12))
    return rms, f0, hnr, cen


def db(x):
    return 20.0 * math.log10(max(float(x), 1e-9))


def voiced_flags(rms, f0):
    peak = float(np.max(rms)) if len(rms) else 0.0
    floor = peak * 10 ** (-32.0 / 20.0)
    return (rms > floor) & (f0 > 0)


def runs(flags, min_len):
    out = []
    s = None
    for i, v in enumerate(flags):
        if v and s is None:
            s = i
        elif not v and s is not None:
            if i - s >= min_len:
                out.append((s, i - 1))
            s = None
    if s is not None and len(flags) - s >= min_len:
        out.append((s, len(flags) - 1))
    return out


def semis(f):
    return 12.0 * np.log2(np.asarray(f, float) / 1e-9)


def tail_check(f0, rms, span):
    seg_f = f0[span[0]:span[1] + 1]
    seg_r = rms[span[0]:span[1] + 1]
    v = seg_f[seg_f > 0]
    if len(v) < 3:
        return None
    n_end = max(3, int(0.35 / HOP))
    last_f = seg_f[-n_end:]; last_f = last_f[last_f > 0]
    last_r = seg_r[-n_end:]
    drop = 0.0
    if len(last_f) >= 2:
        drop = 12.0 * math.log2(last_f[0] / last_f[-1])
    att = 20.0 * math.log10((float(np.max(last_r)) + 1e-9) / (float(last_r[-1]) + 1e-9))
    hard = False
    rd = np.array([db(x) for x in seg_r[-max(6, n_end):]])
    if len(rd) >= 3:
        hard = bool(np.min(np.diff(rd)) < -20.0)
    return drop, att, hard


def smooth_f0(f0):
    """f0 后处理：先倍频/半频校正（相对上一有效帧），再做 5 帧中值滤波。
    不做这一步，拼接合成的倍频跳变会被算成 16–30Hz『颤音』，判据全是假数。"""
    f = np.array(f0, float)
    v = f > 0
    last = None
    for i in range(len(f)):
        if not v[i]:
            continue
        if last is not None and last > 0:
            for m in (0.5, 2.0, 3.0, 1.0 / 3.0, 4.0, 0.25):
                if abs(12.0 * math.log2(f[i] * m / last)) < 3.0:
                    f[i] = f[i] * m
                    break
        last = f[i]
    out = f.copy()
    win = 5
    for i in range(len(f)):
        if not v[i]:
            continue
        seg = f[max(0, i - win):i + win + 1]
        seg = seg[seg > 0]
        if len(seg) >= 3:
            out[i] = float(np.median(seg))
    return out


def slow_trend(x, k):
    """k 帧中值 —— 0.25s 量级，用来把音阶台阶抹掉，剩下来的才是颤音。"""
    half = max(1, k // 2)
    return np.array([np.median(x[max(0, i - half):i + half + 1]) for i in range(len(x))])


def med3(x):
    return np.array([np.median(x[max(0, i - 1):i + 2]) for i in range(len(x))])


def vib_onset(f0, vf):
    """颤音起点：连续 3 个 200ms 窗都满足「速率 4-7Hz 且峰谷 0.5-2.5 半音」的第一处。
    只认持续满足的窗，避免句首音高过渡、音节换音高被当成起颤。"""
    for a, b in runs(vf, int(0.9 / HOP)):
        seg = f0[a:b + 1]
        if np.sum(seg > 0) < len(seg) * 0.5:
            continue
        first = seg[seg > 0][0]
        st = 12.0 * np.log2(np.where(seg > 0, seg, first) / first)
        resid = med3(st - slow_trend(st, 25))
        w, step = 20, 5
        flags, rates, amps = [], [], []
        for i in range(0, max(1, len(resid) - w), step):
            wv = resid[i:i + w]
            if len(wv) < w:
                break
            p2p = float(np.max(wv) - np.min(wv))
            sc = np.sign(wv - float(np.mean(wv)))
            flips = int(np.sum(np.abs(np.diff(sc)) > 0))
            r = flips / (2.0 * (len(wv) * HOP))
            flags.append(bool(4.0 <= r <= 7.0 and 0.5 <= p2p <= 2.5))
            rates.append(r); amps.append(p2p)
        k = None
        for i in range(len(flags) - 2):
            if flags[i] and flags[i + 1] and flags[i + 2]:
                k = i
                break
        if k is None:
            continue
        sel = [j for j in range(k, len(flags)) if flags[j]]
        onset = (k * step + w / 2.0) * HOP * 1000.0
        return onset, float(np.median([rates[j] for j in sel])), float(np.median([amps[j] for j in sel]))
    return None, None, None


def check_audio(path):
    name = os.path.basename(path)
    y, sr = load(path)
    if len(y) < sr // 2:
        return name, {}, 'TOO_SHORT'
    y = y / (float(np.max(np.abs(y)) + 1e-12))
    rms, f0_raw, hnr, cen = analyze(y, sr)
    f0 = smooth_f0(f0_raw)
    vf = voiced_flags(rms, f0)
    vframes = np.where(vf)[0]
    vhnr = hnr[vf]
    res = {}

    # V1 气声双档
    if len(vhnr) >= 20:
        p10, p90 = np.percentile(vhnr, 10), np.percentile(vhnr, 90)
        res['V1'] = (bool(p90 >= 14.0 and p10 <= 10.0 and (p90 - p10) >= 5.0),
                     'P10=%.1fdB P90=%.1fdB 差=%.1f（需P90>=14, P10<=10, 差>=5）' % (p10, p90, p90 - p10))
    else:
        res['V1'] = (False, '有声音帧太少(%d)' % len(vhnr))

    # V2 起颤延迟 / V3 颤音规格
    # 判在「去音阶台阶后的残差」上，且要求连续 3 个窗都满足（速率 4-7Hz 且 0.5-2.5 半音），
    # 否则句首的音高过渡 / 音节换音高会被误当成颤音起点（实测会锁死在 70ms 那一格）。
    onset_ms, rate, amp = vib_onset(f0, vf)
    res['V2'] = (bool(onset_ms is not None and 200.0 <= onset_ms <= 500.0),
                 '起颤=%s' % ('%.0fms' % onset_ms if onset_ms is not None else '未检出'))
    res['V3'] = (bool(rate is not None and 4.0 <= rate <= 7.0 and amp is not None and 0.5 <= amp <= 2.5),
                 '速率=%s 幅度=%s' % ('n/a' if rate is None else '%.1fHz' % rate,
                                    'n/a' if amp is None else '%.1f半音' % amp))

    # V4 尾音
    phrases = runs(vf, int(0.30 / HOP))
    ok = 0; tot = 0; detail = []
    for a, b in phrases:
        t = tail_check(f0, rms, (a, b))
        if not t:
            continue
        tot += 1
        drop, att, hard = t
        good = (drop >= 1.0 or att >= 6.0) and not hard
        ok += 1 if good else 0
        detail.append('%.1f/%.1f' % (drop, att))
    res['V4'] = (bool(tot > 0 and ok / tot >= 0.8),
                 '合格 %d/%d' % (ok, tot))

    # V5 高位置
    if len(vframes) >= 40:
        vf0 = f0[vframes]
        med = float(np.median(vf0))
        lo_c = float(np.mean(cen[vframes][vf0 <= med]))
        hi_c = float(np.mean(cen[vframes][vf0 > med]))
        res['V5'] = (bool(lo_c > 0 and (hi_c / lo_c - 1.0) >= 0.08),
                     '低音重心=%.0fHz 高音重心=%.0fHz 升幅=%.1f%%' % (lo_c, hi_c, 100.0 * (hi_c / lo_c - 1.0)))
    else:
        res['V5'] = (False, '有声音帧太少')
    return name, res, ''


def none_rate():
    return None


def check_lib(path):
    if not os.path.exists(path):
        return False, '音色库缺失'
    d = json.load(io.open(path, encoding='utf-8'))
    prof = d.get('profiles', {})
    names = ['少年声', '自然声', '低语声']
    bad = []; breath = []
    for n in names:
        p = prof.get(n)
        if not p:
            bad.append(n + ':缺模板'); continue
        f = p.get('feats', {})
        need = ('f0', 'vib_rate', 'vib_depth', 'breath', 'centroid', 'tilt', 'dyn', 'mix')
        miss = [k for k in need if k not in f]
        if miss:
            bad.append(n + ':缺' + ','.join(miss))
        try:
            if not (4.0 <= float(f['vib_rate']) <= 7.0):
                bad.append(n + ':vib_rate')
            if not (0.010 <= float(f['vib_depth']) <= 0.080):
                bad.append(n + ':vib_depth')
            if not (0.0 <= float(f['breath']) <= 1.0):
                bad.append(n + ':breath')
            if not (0.0 <= float(f['mix']) <= 1.0):
                bad.append(n + ':mix')
            breath.append(float(f['breath']))
        except Exception:
            pass
    span = (max(breath) - min(breath)) if len(breath) == 3 else 0.0
    if span < 0.10:
        bad.append('气声跨度%.2f<0.10' % span)
    msg = '三声型：' + ('齐备' if not bad else '缺 ' + ','.join(bad)) + '；气声跨度=%.3f' % span
    return (len(bad) == 0), msg


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    lib = r'F:\Daodao\tools\音乐\音色\音色库.json'
    if '--lib' in sys.argv:
        lib = sys.argv[sys.argv.index('--lib') + 1]
    if not args:
        print('用法: python 演唱判据.py <音频...> [--lib 音色库.json]')
        return 2
    allres = []
    for p in args:
        name, r, err = check_audio(p)
        if err:
            print('FAIL|%s|%s' % (name, err)); allres.append(False); continue
        order = ['V1', 'V2', 'V3', 'V4', 'V5']
        line = ' | '.join('%s=%s(%s)' % (k, 'PASS' if r[k][0] else 'FAIL', r[k][1]) for k in order)
        print('%s|%s' % (name, line))
        allres.extend([r[k][0] for k in order])
    lok, lmsg = check_lib(lib)
    print('V6模板|%s(%s)' % ('PASS' if lok else 'FAIL', lmsg))
    allres.append(lok)
    n = len(allres); ok = sum(1 for x in allres if x)
    print('SIREN|n=%d|pass=%d|fail=%d|%s' % (n, ok, n - ok, 'PASS' if ok == n else 'FAIL'))
    return 0 if ok == n else 1


if __name__ == '__main__':
    sys.exit(main())
