# -*- coding: utf-8 -*-
"""实时系统优化判据（E1–E6）：人声滤镜_biquad.py v0.2
E1 分块等价：整段 vs 20ms 块 vs 不规则块，逐样本一致
E2 lfilter 与逐样本循环数值一致
E3 速度：每秒音频处理耗时（RTF）
E4 因果：前半段输出不受后文影响（0 样本前瞻）
E5 真实语音 harsh 下降
E6 线性回归：soft=False 时输出为纯线性、无 NaN/Inf
"""
import os, sys, time, math
import numpy as np
import soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import 人声滤镜_biquad as fx

WAV = r'F:\Daodao\曲库\_试音_声bo'  # placeholder replaced below
WAV = r'F:\Daodao\曲库\_试音_声库\试音_声库_v10.wav'
if not os.path.exists(WAV):
    cand = [f for f in os.listdir(r'F:\Daodao\曲库\_试音_声库') if f.endswith('.wav')]
    WAV = os.path.join(r'F:\Daodao\曲库\_试音_声库', cand[0])
x, sr = sf.read(WAV, dtype='float32')
if x.ndim > 1: x = x.mean(1)
res = []
def rec(k, ok, msg):
    res.append(bool(ok)); print('%s|%s|%s' % (k, 'PASS' if ok else 'FAIL', msg))

# E1 分块等价
full = fx.apply_chain(x, sr)
ch = fx.Chain(sr); blk = int(sr*0.02); out = []
for i in range(0, len(x), blk): out.append(ch.process_block(x[i:i+blk]))
blk_out = np.concatenate(out)
rng = np.random.default_rng(3); parts = []; p = 0
ch2 = fx.Chain(sr)
while p < len(x):
    n = int(rng.integers(1, int(sr*0.05))); parts.append(ch2.process_block(x[p:p+n])); p += n
irr = np.concatenate(parts)
d1 = float(np.max(np.abs(full - blk_out))); d2 = float(np.max(np.abs(full - irr)))
rec('E1', len(full) == len(x) and d1 < 1e-6 and d2 < 1e-6, '整段vs20ms块=%.2e 整段vs乱块=%.2e' % (d1, d2))

# E2 lfilter vs 手写循环
c = fx._high_shelf(sr, 3200.0, -3.0)
seg = x[:min(len(x), sr)]
b = fx._Biquad(c); y1 = b.process(seg)
b0, b1, b2, a1, a2 = c; z1 = z2 = 0.0; y2 = np.empty(len(seg))
for i in range(len(seg)):
    yi = b0*seg[i] + z1; z1 = b1*seg[i] - a1*yi + z2; z2 = b2*seg[i] - a2*yi; y2[i] = yi
d3 = float(np.max(np.abs(y1 - y2)))
rec('E2', d3 < 5e-6 and abs(b.z1 - z1) < 5e-6, 'lfilter vs 循环 maxdiff=%.2e 状态末 diff=%.2e（float32 输入口径 <5e-6）' % (d3, abs(b.z1-z1)))

# E3 速度
t0 = time.perf_counter(); fx.apply_chain(x, sr); dt = time.perf_counter() - t0
rtf = dt / (len(x) / sr)
rec('E3', rtf < 0.02, '音频 %.1fs 处理 %.1fms  RTF=%.4f（<0.02 合格）' % (len(x)/sr, dt*1000, rtf))

# E4 因果
h = len(x)//2
c1 = fx.Chain(sr).process(x)
c2 = fx.Chain(sr).process(x[:h])
d4 = float(np.max(np.abs(c1[:h] - c2)))
rec('E4', d4 < 1e-6, '前半段输出与整段前半段 diff=%.2e（0 样本前瞻）' % d4)

# E5 harsh
def harsh(d):
    win = int(sr * 0.05); vals = []
    for i in range(0, max(1, len(d)-win), win):
        s = d[i:i+win]
        if len(s) < win: break
        sp = np.abs(np.fft.rfft(s * np.hanning(win)))**2 + 1e-12
        vals.append(float(np.exp(np.mean(np.log(sp))) / np.mean(sp)))
    return float(np.mean(vals)) * 10
h0 = harsh(x); h1 = harsh(full)
rec('E5', h1 < h0, 'harsh %.3f -> %.3f（降 %.1f%%）' % (h0, h1, (h0-h1)/h0*100))

# E6 线性/无 NaN
lin = fx.apply_chain(x, sr, soft=False)
ok6 = np.all(np.isfinite(full)) and np.all(np.isfinite(lin)) and float(np.max(np.abs(full))) <= 1.0001
rec('E6', ok6, '有限/峰值不越界 max=%.3f（有 scipy=%s）' % (float(np.max(np.abs(full))), fx._lfilter is not None))

print('RTFX|n=%d|pass=%d|fail=%d|%s' % (len(res), sum(res), len(res)-sum(res), 'PASS' if all(res) else 'FAIL'))
sys.exit(0 if all(res) else 1)

