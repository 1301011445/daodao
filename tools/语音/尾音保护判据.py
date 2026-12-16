# -*- coding: utf-8 -*-
r"""第5类三轮（Whisper/sherpa-onnx/Vosk）：VAD 尾音保护（hangover）判据 H1-H6
真跑：python -X utf8 F:\Daodao\tools\语音\尾音保护判据.py
依据：sherpa-onnx c-api.h min_silence_duration / silero utils_vad.py speech_pad_ms /
      Switchboard Audio SDK SileroVAD（端点包络 padding 100-200ms）
"""
import os, sys, subprocess
ROOT = r'F:\Daodao'
sys.path.insert(0, os.path.join(ROOT, 'src', '桌面分身'))
import hear

BLK = hear.VAD_WIN

def run(seq, max_sec=6.0):
    g = hear.VadGate(block=BLK, sil_sec=hear.VAD_STOP_SIL)
    stop_t = None
    for rms, low in seq:
        g.feed(rms, low)
        if g.should_stop(g.t):
            stop_t = g.t
            break
        if g.t >= max_sec:
            break
    return stop_t, g.spoke

def seg(speech_sec, tail_sec, tail_rms, tail_low, speech_rms=900, speech_low=8.0, noise_rms=40.0, noise_low=1.0):
    s = [(speech_rms, speech_low)] * int(round(speech_sec / BLK))
    s += [(tail_rms, tail_low)] * int(round(tail_sec / BLK))
    s += [(noise_rms, noise_low)] * int(round(2.5 / BLK))
    return s

res = []
def chk(name, ok, detail):
    res.append((name, ok, detail))

SP = 0.60
# H1 弱尾音保护：0.30s 弱尾音(rms 250, low 5%) 不得计入静音，收尾推迟到 tail+0.45s 后
t, spoke = run(seg(SP, 0.30, 250, 5.0))
d = None if t is None else t - SP
chk('H1 弱尾音保护', d is not None and 0.70 <= d <= 0.88, 'delay=%.3f s (期望 0.70-0.88)' % (d if d is not None else -1))
# H1b 老口径对照：低于 off*0.7 的真静音(120) 仍按 0.45 收尾
t2, _ = run(seg(SP, 0.30, 120, 5.0))
d2 = None if t2 is None else t2 - SP
chk('H1b 真静音不拖延', d2 is not None and 0.42 <= d2 <= 0.56, 'delay=%.3f s' % (d2 if d2 is not None else -1))
# H2 拖音上限：2.0s 持续弱音只保护 VAD_TAIL_CAP=0.30s，之后照常收尾
t3, _ = run(seg(SP, 2.0, 250, 5.0), max_sec=5.0)
d3 = None if t3 is None else t3 - SP
chk('H2 保护有上限', d3 is not None and 0.70 <= d3 <= 0.86 and hear.VAD_TAIL_CAP <= 0.32, 'delay=%.3f s cap=%.2f' % (d3 if d3 is not None else -1, hear.VAD_TAIL_CAP))
# H3 纯底噪不误说话、不收尾（永不 spoke）
t4, spoke4 = run([(200.0, 3.5)] * int(3.0 / BLK), max_sec=3.0)
chk('H3 底噪不误触发', (t4 is None) and (not spoke4), 'spoke=%s stop=%s' % (spoke4, t4))
# H4 频带不对的低频嗡嗡声不算尾音保护（low 1.0 < OFF_LOW）→ 仍 0.45 收尾
t5, _ = run(seg(SP, 0.30, 250, 1.0))
d5 = None if t5 is None else t5 - SP
chk('H4 非人声频带不保护', d5 is not None and 0.42 <= d5 <= 0.56, 'delay=%.3f s' % (d5 if d5 is not None else -1))
# H5 参数在位：比例 0.5-0.8、上限 0.20-0.40 秒，且不超过 silence 门限
chk('H5 参数在位', 0.5 <= hear.VAD_TAIL_RATIO <= 0.8 and 0.20 <= hear.VAD_TAIL_CAP <= hear.VAD_STOP_SIL,
    'ratio=%.2f cap=%.2f sil=%.2f' % (hear.VAD_TAIL_RATIO, hear.VAD_TAIL_CAP, hear.VAD_STOP_SIL))
# H6 回归：首轮 vad_判据.py 仍全 PASS
r = subprocess.run([sys.executable, '-X', 'utf8', os.path.join(ROOT, 'tools', '语音', 'vad_判据.py')],
                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
out = r.stdout.decode('utf-8', 'replace').strip().splitlines()
chk('H6 首轮VAD判据回归', ('bad=0' in out[-1]) if out else False, out[-1] if out else 'no output')

npass = sum(1 for x in res if x[1])
for n, ok, dt in res:
    print('%s | %s | %s' % ('PASS' if ok else 'FAIL', n, dt))
print('TAIL|n=%d|pass=%d|fail=%d|%s' % (len(res), npass, len(res) - npass, 'PASS' if npass == len(res) else 'FAIL'))
