# -*- coding: utf-8 -*-
"""识别性能判据（第5类二轮）：Silero VAD ONNX 口径 + RTF + 分段合理性。
真跑：E:\\Python313\\python.exe -X utf8 tools\\语音\\识别性能判据.py
"""
import os, sys, time, json, glob
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from silero_vad import SileroVAD, read_wav16, WIN, SR, TH_ON, TH_OFF

MODEL = os.path.join(HERE, 'silero_vad.onnx')
WAV = r'F:\Daodao\_归档\调试临时_20261112\_t_zh16.wav'
RTF_MAX = 0.05
res = []


def chk(code, name, ok, ev):
    res.append((code, name, bool(ok), ev))
    print('  %-4s %-22s %s  %s' % (code, name, 'PASS' if ok else 'FAIL', ev))


def main():
    if not os.path.exists(MODEL):
        chk('W1', '模型在位', False, '缺 %s' % MODEL); return
    size = os.path.getsize(MODEL)
    vad = SileroVAD(MODEL)
    shapes = [i.shape for i in vad.sess.get_inputs()]
    chk('W1', '模型可加载/输入形状', size > 1_000_000, '%d B, in=%s' % (size, shapes[0]))

    a = read_wav16(WAV) if os.path.exists(WAV) else None
    if a is None:
        chk('W2', '样本音可读', False, '缺 %s' % WAV); return
    dur = len(a) / SR
    sil = np.zeros(WIN * 40, dtype=np.float32)
    vad.reset(); s_p = vad.prob(sil[-WIN:]); 
    chk('W2', '静音概率低', s_p < 0.1, 'silence p=%.3f' % s_p)

    ps = vad.probs(a)
    mx = max(ps) if ps else 0
    chk('W3', '语音概率高', mx >= 0.60, 'max p=%.3f, frames=%d' % (mx, len(ps)))

    chk('W4', '窗/跳步口径', WIN == 512, 'win=512(32ms) hop=512 无重叠, 16k')

    t0 = time.perf_counter(); vad.probs(a); dt = time.perf_counter() - t0
    rtf = dt / dur
    chk('W5', '实时率 RTF≤0.05', rtf <= RTF_MAX, 'rtf=%.4f (%.3fs/%.2fs)' % (rtf, dt, dur))

    segs = vad.segments(a)
    speech = sum(e - s for s, e in segs)
    ratio = speech / dur if dur else 0
    chk('W6', '分段合理', len(segs) >= 1 and 0.10 <= ratio <= 0.95,
        'segs=%d ratio=%.2f %s' % (len(segs), ratio, segs[:3]))

    chk('W7', '迟滞阈值对偶', TH_ON > TH_OFF > 0 and TH_ON == 0.5,
        'on=%.2f off=%.2f' % (TH_ON, TH_OFF))

    n = len(res); p = sum(1 for r in res if r[2])
    print('VADQ|n=%d|pass=%d|fail=%d|%s' % (n, p, n - p, 'PASS' if p == n else 'FAIL'))
    json.dump([{'code': c, 'name': nm, 'pass': ok, 'ev': ev} for c, nm, ok, ev in res],
              open(os.path.join(HERE, '识别性能判据_结果.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
