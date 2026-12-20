# -*- coding: utf-8 -*-
# 歌曲专业判据 v1.0 | 2026-12-19 | 读「歌曲要专业」而订
# 用法: python 歌曲专业判据.py <wav...> [--json out.json]
# 口径来源:
#   ITU-R BS.1770-4 / EBU Tech 3342 (LRA) : 集成响度、真峰值、响度范围
#   CD-DA (IEC 60908) 44.1kHz/16bit 立体声; 流媒体分销交付 44.1/48k 立体声
#   Spotify/YouTube 响度归一化目标 -14 LUFS; Apple Music -16 LUFS
#   常见母带交付: 真峰值 <= -1 dBTP; 立体声相关 > 0 (单声道兼容); 不得 L==R 假立体声
import sys, os, json, math, wave
import numpy as np

try:
    from scipy.signal import resample_poly
    HAVE_SCIPY = True
except Exception:
    HAVE_SCIPY = False

def read_wav(path):
    with wave.open(path, 'rb') as w:
        fs, ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
        raw = w.readframes(n)
    if sw == 2:
        d = np.frombuffer(raw, dtype='<i2').astype(np.float64) / 32768.0
    elif sw == 3:
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3).astype(np.int32)
        v = b[:,0] | (b[:,1] << 8) | (b[:,2] << 16)
        v = np.where(v >= 1 << 23, v - (1 << 24), v)
        d = v.astype(np.float64) / float(1 << 23)
    elif sw == 4:
        d = np.frombuffer(raw, dtype='<i4').astype(np.float64) / float(1 << 31)
    else:
        raise ValueError('bit depth %d' % sw)
    return fs, d.reshape(-1, ch), sw

def _bq_highshelf(fs, f0, G, Q):
    A = 10 ** (G / 40.0); w0 = 2 * math.pi * f0 / fs; al = math.sin(w0) / (2 * Q); c = math.cos(w0)
    b0 = A * ((A + 1) + (A - 1) * c + 2 * math.sqrt(A) * al); b1 = -2 * A * ((A - 1) + (A + 1) * c)
    b2 = A * ((A + 1) + (A - 1) * c - 2 * math.sqrt(A) * al); a0 = (A + 1) - (A - 1) * c + 2 * math.sqrt(A) * al
    a1 = 2 * ((A - 1) - (A + 1) * c); a2 = (A + 1) - (A - 1) * c - 2 * math.sqrt(A) * al
    return [b0/a0, b1/a0, b2/a0], [1.0, a1/a0, a2/a0]

def _bq_highpass(fs, f0, Q):
    w0 = 2 * math.pi * f0 / fs; al = math.sin(w0) / (2 * Q); c = math.cos(w0)
    b0 = (1 + c) / 2; b1 = -(1 + c); b2 = (1 + c) / 2; a0 = 1 + al; a1 = -2 * c; a2 = 1 - al
    return [b0/a0, b1/a0, b2/a0], [1.0, a1/a0, a2/a0]

def k_weight(x, fs):
    try:
        from scipy.signal import lfilter
        b, a = _bq_highshelf(fs, 1681.974450955533, 3.999843853973347, 0.7071752369554196)
        y = lfilter(b, a, x, axis=0)
        b, a = _bq_highpass(fs, 38.13547087602444, 0.5002454629685694)
        return lfilter(b, a, y, axis=0)
    except Exception:
        # 无 scipy 时用频域幅频近似不可靠，直接跳过 K 加权（仅限无 scipy 环境）
        return x


def _sliding_mean_sq(x, fs, win_s, hop_s):
    """x:(n,ch) → 每窗各声道均方之和 z（BS.1770）"""
    n = x.shape[0]; blk = int(round(win_s * fs)); hop = max(1, int(round(hop_s * fs)))
    if n < blk:
        blk = n; hop = max(1, n // 4)
    starts = np.arange(0, n - blk + 1, hop)
    x2 = x * x
    cs = np.vstack([np.zeros((1, x.shape[1])), np.cumsum(x2, axis=0)])
    z = np.zeros(len(starts))
    for c in range(x.shape[1]):
        z += (cs[starts + blk, c] - cs[starts, c]) / blk
    return z, blk

def integrated_lufs(xk, fs):
    z, _ = _sliding_mean_sq(xk, fs, 0.4, 0.1)
    abs_g = 10 ** ((-70.0 + 0.691) / 10.0)
    z1 = z[z > abs_g]
    if z1.size == 0: return -70.0
    ung = -0.691 + 10 * math.log10(z1.mean())
    z2 = z1[z1 > 10 ** ((ung - 10.0 + 0.691) / 10.0)]
    if z2.size == 0: z2 = z1
    return -0.691 + 10 * math.log10(z2.mean())

def lra_lu(xk, fs):
    """EBU Tech 3342: 3s 短时响度, 100ms 步进, -70 绝对门 + -20 LU 相对门, P95-P10"""
    z, _ = _sliding_mean_sq(xk, fs, 3.0, 0.1)
    abs_g = 10 ** ((-70.0 + 0.691) / 10.0)
    z1 = z[z > abs_g]
    if z1.size == 0: return 0.0
    ung = -0.691 + 10 * math.log10(z1.mean())
    z2 = z1[z1 > 10 ** ((ung - 20.0 + 0.691) / 10.0)]
    if z2.size == 0: z2 = z1
    st = -0.691 + 10 * np.log10(z2)
    return float(np.percentile(st, 95) - np.percentile(st, 10))

def true_peak_db(x):
    pk = float(np.max(np.abs(x))) if x.size else 0.0
    if HAVE_SCIPY:
        for c in range(x.shape[1]):
            up = resample_poly(x[:, c], 4, 1)
            pk = max(pk, float(np.max(np.abs(up))))
    return 20 * math.log10(pk) if pk > 0 else -120.0

def analyze(path):
    fs, d, sw = read_wav(path)
    n, ch = d.shape
    m = d.mean(axis=1)
    r = {'file': os.path.basename(path), 'fs': fs, 'ch': ch, 'bit': sw * 8, 'dur_s': round(n / fs, 2)}
    peak = float(np.max(np.abs(d)))
    rms = float(np.sqrt(np.mean(d ** 2)))
    r['peak_db'] = round(20 * math.log10(peak), 2) if peak > 0 else -120
    r['rms_db'] = round(20 * math.log10(rms), 2) if rms > 0 else -120
    xk = k_weight(d, fs)
    r['lufs'] = round(integrated_lufs(xk, fs), 2)
    r['lra'] = round(lra_lu(xk, fs), 2)
    r['tp_db'] = round(true_peak_db(d), 2)
    r['plr'] = round(r['tp_db'] - r['lufs'], 2)
    r['clip'] = int(np.sum(np.abs(d) >= 0.999))
    r['dc'] = round(float(d.mean()), 6)
    # 频谱
    nfft = min(n, fs * 180)
    seg = m[:nfft] * np.hanning(nfft)
    X = np.abs(np.fft.rfft(seg)) ** 2
    f = np.fft.rfftfreq(nfft, 1 / fs)
    tot = float(X.sum()) + 1e-30
    cs = np.cumsum(X) / tot
    r['roll95'] = int(f[min(len(f) - 1, int(np.searchsorted(cs, 0.95)))])
    r['roll99'] = int(f[min(len(f) - 1, int(np.searchsorted(cs, 0.99)))])
    bands = [('0-60', 0, 60), ('60-250', 60, 250), ('250-1k', 250, 1000), ('1k-4k', 1000, 4000), ('4k-8k', 4000, 8000), ('8k-20k', 8000, 20000)]
    r['bands'] = {k: round(100 * float(X[(f >= a) & (f < b)].sum()) / tot, 2) for k, a, b in bands}
    r['hi_pct'] = round(r['bands']['4k-8k'] + r['bands']['8k-20k'], 2)
    # 立体声
    if ch == 2:
        L, R = d[:, 0], d[:, 1]
        if np.std(L) > 0 and np.std(R) > 0:
            r['corr'] = round(float(np.corrcoef(L, R)[0, 1]), 4)
        else:
            r['corr'] = 1.0
        side = float(np.mean((L - R) ** 2)); mid = float(np.mean((L + R) ** 2))
        r['side_mid_db'] = round(10 * math.log10(side / mid), 1) if side > 0 and mid > 0 else -120.0
    else:
        r['corr'] = None; r['side_mid_db'] = None
    # 头尾
    r['head_abs'] = round(float(np.max(np.abs(d[0]))), 4)
    thr = 10 ** (-60 / 20.0)
    nz = np.where(np.abs(m) > thr)[0]
    r['tail_silence_s'] = round((n - 1 - int(nz[-1])) / fs, 3) if nz.size else round(n / fs, 2)
    last = m[-int(0.5 * fs):]
    r['tail500_db'] = round(20 * math.log10(float(np.sqrt(np.mean(last ** 2))) + 1e-12), 1)
    r['tail_drop_db'] = round(r['rms_db'] - r['tail500_db'], 1)
    return r

def gates(r):
    g = []
    def add(code, name, ok, val):
        g.append((code, name, bool(ok), val))
    add('S1', '采样率≥44.1kHz(CD/流媒体交付)', r['fs'] >= 44100, '%dHz' % r['fs'])
    add('S2', '立体声(2声道)', r['ch'] == 2, '%dch' % r['ch'])
    add('S3', '位深≥16bit', r['bit'] >= 16, '%dbit' % r['bit'])
    add('L1', '集成响度∈[-16.5,-12.5]LUFS(Apple-16/Spotify-14)', -16.5 <= r['lufs'] <= -12.5, '%.2f LUFS' % r['lufs'])
    add('L2', '真峰值≤-1.0 dBTP', r['tp_db'] <= -1.0, '%.2f dBTP' % r['tp_db'])
    add('L3', 'LRA∈[1.5,15]LU(EBU3342)', 1.5 <= r['lra'] <= 15.0, '%.2f LU' % r['lra'])
    add('L4', 'PLR∈[6,18]dB(动态未压扁/未放任)', 6.0 <= r['plr'] <= 18.0, '%.2f dB' % r['plr'])
    if r['ch'] == 2:
        add('ST1', '立体声相关>0(单声道兼容)', r['corr'] is not None and r['corr'] > 0.0, 'corr=%s' % r['corr'])
        add('ST2', '侧声道≥-25dB(非假立体声)', r['side_mid_db'] is not None and r['side_mid_db'] >= -25.0, 'side/mid=%s dB' % r['side_mid_db'])
    else:
        add('ST1', '立体声相关>0(单声道兼容)', False, '单声道，无立体声信息')
        add('ST2', '侧声道≥-25dB(非假立体声)', False, '单声道，无侧声道')
    add('F1', '4–20kHz 能量≥1.5%(高频延伸)', r['hi_pct'] >= 1.5, '%.2f%%' % r['hi_pct'])
    add('F2', '频谱rolloff95≥3500Hz', r['roll95'] >= 3500, '%dHz' % r['roll95'])
    add('C1', '满幅削波样本=0', r['clip'] == 0, '%d' % r['clip'])
    add('C2', '开头无硬切(|x[0]|≤0.03)', r['head_abs'] <= 0.03, '%.4f' % r['head_abs'])
    add('C3', '结尾有收尾(尾静音≥0.3s 或末500ms跌落≥12dB)', r['tail_silence_s'] >= 0.3 or r['tail_drop_db'] >= 12.0, 'silence=%.2fs drop=%.1fdB' % (r['tail_silence_s'], r['tail_drop_db']))
    return g

def main():
    av = sys.argv[1:]; args = []; jout = None; i = 0
    while i < len(av):
        if av[i] == '--json':
            jout = av[i + 1]; i += 2; continue
        if av[i].startswith('--'):
            i += 1; continue
        args.append(av[i]); i += 1
    allr = []; tot_c = tot_p = tot_f = 0
    for p in args:
        r = analyze(p); g = gates(r); r['gates'] = g
        allr.append(r)
        pc = sum(1 for x in g if x[2]); fc = len(g) - pc
        tot_c += len(g); tot_p += pc; tot_f += fc
        print('== %s' % r['file'])
        print('   fs=%d ch=%d bit=%d dur=%.2fs peak=%.2fdBFS rms=%.2fdBFS LUFS=%.2f LRA=%.2f TP=%.2fdBTP PLR=%.2f clip=%d DC=%.5f' % (
            r['fs'], r['ch'], r['bit'], r['dur_s'], r['peak_db'], r['rms_db'], r['lufs'], r['lra'], r['tp_db'], r['plr'], r['clip'], r['dc']))
        print('   bands%%: ' + ' '.join('%s=%.2f' % (k, v) for k, v in r['bands'].items()) + ' roll95=%d roll99=%d corr=%s side/mid=%s' % (r['roll95'], r['roll99'], r['corr'], r['side_mid_db']))
        for code, name, ok, val in g:
            print('   %-3s %-4s %s | %s' % (code, 'PASS' if ok else 'FAIL', name, val))
        print('   -> %s: %d/%d PASS' % (r['file'], pc, len(g)))
    verdict = 'PASS' if tot_f == 0 and tot_c > 0 else 'FAIL'
    print('SONGPRO|files=%d|checks=%d|pass=%d|fail=%d|%s' % (len(args), tot_c, tot_p, tot_f, verdict))
    if jout:
        with open(jout, 'w', encoding='utf-8') as fh:
            json.dump(allr, fh, ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
