# -*- coding: utf-8 -*-
import wave, numpy as np, sys
p = sys.argv[1]
with wave.open(p, 'rb') as w:
    pr = w.getparams(); raw = w.readframes(w.getnframes())
a = np.frombuffer(raw, dtype='<i2').astype(np.float32) / 32768.0
if pr.nchannels > 1:
    a = a.reshape(-1, pr.nchannels).mean(axis=1)
sr = pr.framerate
hop = int(0.5 * sr)
n = len(a) // hop
rms = np.array([np.sqrt((a[i*hop:(i+1)*hop]**2).mean()+1e-12) for i in range(n)])
db = 20*np.log10(rms)
print('len %.1fs median %.1f max %.1f' % (len(a)/sr, np.median(db), db.max()))
for i in range(0, n, 8):
    print('%5.1fs %6.1f' % (i*0.5, db[i]), end='   ')
    if (i//8) % 4 == 3: print()
