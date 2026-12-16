# -*- coding: utf-8 -*-
r"""第5类四轮（Whisper/sherpa-onnx/Vosk）：首音前置缓冲 speech_pad 判据 P1-P7
真跑：python -X utf8 F:\Daodao\tools\语音\首音前置判据.py
依据：snakers4/silero-vad utils_vad.py VADIterator(speech_pad_ms=30，起音不跨过上一段尾)
      Switchboard Audio SDK SileroVAD 文档（speechPadMs 100-200ms 才捡得回被切掉的首音素）
      sherpa-onnx silero-vad 文档（window 512 样本 = 32ms @16k）
"""
import io
import os
import subprocess
import sys

ROOT = r'F:\Daodao'
SRC = os.path.join(ROOT, 'src', '桌面分身', 'hear.py')
sys.path.insert(0, os.path.join(ROOT, 'src', '桌面分身'))
import hear

BLK = hear.VAD_WIN
NOISE = (40.0, 1.0)
SPEECH = (900.0, 8.0)


def run(seq, max_sec=6.0):
    g = hear.VadGate(block=BLK, sil_sec=hear.VAD_STOP_SIL)
    for rms, low in seq:
        g.feed(rms, low)
        if g.t >= max_sec or g.should_stop(g.t):
            break
    return g


res = []


def chk(name, ok, detail):
    res.append((name, ok, detail))


# P1 参数在位：≥100ms（Switchboard 建议 100-200ms），≤0.25s，且是整块数以内
chk('P1 缓冲参数在位', 0.10 <= hear.VAD_PAD <= 0.25, 'VAD_PAD=%.3f s (期望 0.10-0.25)' % hear.VAD_PAD)

# P2 起音回退：0.256s 底噪后说话 → onset_raw≈0.256，onset_t=onset_raw-VAD_PAD，回退量 ≥100ms
n_pre = 8
seq = [NOISE] * n_pre + [SPEECH] * 20 + [NOISE] * 20
g2 = run(seq)
back = g2.onset_raw - g2.onset_t
chk('P2 起音回退>=100ms', g2.spoke and g2.onset_raw >= 0.20 and back >= 0.10 and abs(back - hear.VAD_PAD) <= BLK * 0.5,
    'onset_raw=%.3f onset_t=%.3f 回退=%.3f s' % (g2.onset_raw, g2.onset_t, back))

# P3 不早于 0：开口第一块就是语音 → onset_t 钳到 0.0
g3 = run([SPEECH] * 20 + [NOISE] * 20)
chk('P3 不越界到负', g3.spoke and g3.onset_raw <= BLK + 1e-9 and g3.onset_t == 0.0,
    'onset_raw=%.3f onset_t=%.3f' % (g3.onset_raw, g3.onset_t))

# P4 只记一次：停顿后再说话，onset_t 不被第二段改掉
first = g2.onset_t
g4 = hear.VadGate(block=BLK, sil_sec=hear.VAD_STOP_SIL)
for x in [NOISE] * n_pre + [SPEECH] * 20 + [NOISE] * 24 + [SPEECH] * 18 + [NOISE] * 12:
    g4.feed(*x)
    if g4.t >= 6.0:
        break
chk('P4 起音只记一次', g2.spoke and g4.spoke and g4.onset_t == first and g4.onset_raw == g2.onset_raw,
    'first_onset=%.3f after=%.3f raw=%.3f/%.3f' % (first, g4.onset_t, g4.onset_raw, g2.onset_raw))

# P5 wav 裁剪实测：1.5s 合成阵列，裁后长度 = N - round(onset_t*fs)，且起音前保留 ≥100ms
import numpy as np
fs = 16000
raw = np.arange(int(1.5 * fs), dtype=np.int16)
out = hear.trim_to_onset(raw, fs, g2)
s0 = int(round(g2.onset_t * fs))
keep_before = g2.onset_raw * fs - s0
chk('P5 裁剪点对齐起音-缓冲', len(out) == len(raw) - s0 and s0 > 0 and keep_before >= 0.10 * fs,
    's0=%d len %d->%d 起音前保留=%.0fms' % (s0, len(raw), len(out), 1000.0 * keep_before / fs))

# P5b 没确认说话 → 原样返回，不乱裁
g5 = run([NOISE] * 30)
same = hear.trim_to_onset(raw, fs, g5)
chk('P5b 未说话不裁', (same is raw) and len(same) == len(raw) and not g5.spoke, 'spoke=%s len=%d' % (g5.spoke, len(same)))

# P6 落地在位：record_with_vad 真调用 trim_to_onset（静态核）
src = io.open(SRC, encoding='utf-8').read()
chk('P6 录音函数已接裁剪', 'raw = trim_to_onset(raw, fs_in, gate)' in src and 'def trim_to_onset' in src,
    'trim_to_onset 调用=%d 定义=%d' % (src.count('trim_to_onset(raw, fs_in, gate)'), src.count('def trim_to_onset')))

# P7 回归：上一轮 尾音保护判据.py 仍全 PASS
r = subprocess.run([sys.executable, '-X', 'utf8', os.path.join(ROOT, 'tools', '语音', '尾音保护判据.py')],
                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
outl = r.stdout.decode('utf-8', 'replace').strip().splitlines()
chk('P7 尾音保护回归', ('TAIL|' in (outl[-1] if outl else '')) and outl[-1].endswith('PASS'), outl[-1] if outl else 'no output')

npass = sum(1 for x in res if x[1])
for n, ok, dt in res:
    print('%s | %s | %s' % ('PASS' if ok else 'FAIL', n, dt))
print('PAD|n=%d|pass=%d|fail=%d|%s' % (len(res), npass, len(res) - npass, 'PASS' if npass == len(res) else 'FAIL'))