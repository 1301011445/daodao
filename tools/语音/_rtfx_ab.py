# -*- coding: utf-8 -*-
import importlib.util, time, numpy as np, soundfile as sf
p = r'F:\Daodao\tools\语音\_old_fx_tmp.py'
spec = importlib.util.spec_from_file_location('oldfx', p); old = importlib.util.module_from_spec(spec); spec.loader.exec_module(old)
new = importlib.import_module('人声滤镜_biquad') if False else None
import sys; sys.path.insert(0, r'F:\Daodao\tools\语音'); import 人声滤镜_biquad as new
x, sr = sf.read(r'F:\Daodao\曲库\_试音_声库\试音_声库_v10.wav', dtype='float32')
if x.ndim > 1: x = x.mean(1)
def bench(mod):
    t0 = time.perf_counter(); y = mod.apply_chain(x, sr); dt = time.perf_counter() - t0
    return dt, y
d_old, y_old = bench(old); d_new, y_new = bench(new)
print('OLD %.1fms RTF=%.4f | NEW %.1fms RTF=%.4f | 加速 %.1fx | maxdiff %.2e' % (d_old*1000, d_old/(len(x)/sr), d_new*1000, d_new/(len(x)/sr), d_old/max(d_new,1e-9), float(np.max(np.abs(y_old - y_new)))))

