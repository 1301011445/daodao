# -*- coding: utf-8 -*-
"""第5类五轮 判据：用真实录音（TTS 缓存 wav）回放，核对 VAD_PAD 首音前置与 live 喂流裁剪点。
V1 真波形能触发说话；V2 onset_raw 对准真实首音；V3 onset_t=raw-pad 且不晚于首音；
V4 trim_to_onset 裁后首段仍含完整首音；V5 live 缓冲按 preroll_cut 恰好从 onset 块起喂；
V6 前导静音拉长 1s 时 onset_t 跟着后移；V7 回归：首音前置判据 + 尾音保护判据。
"""
import os, sys, wave, subprocess
import numpy as np
BASE = r'F:\Daodao\src\桌面分身'
sys.path.insert(0, BASE)
import hear

FS = 16000
BLK = hear.VAD_WIN
B = int(FS * BLK)
res = []
def rec(k, ok, msg):
    res.append(ok)
    print('%s|%s|%s' % (k, 'PASS' if ok else 'FAIL', msg))

# 真实语音：TTS 缓存里挑 12-16 的 daovoice wav
cand = os.path.join(os.environ.get('TEMP', r'C:\Users\LDY\AppData\Local\Temp'), 'daovoice', '2063464028.wav')
w = wave.open(cand, 'rb'); fs0 = w.getframerate(); n = w.getnframes()
x = np.frombuffer(w.readframes(n), dtype=np.int16).copy(); w.close()
x16 = hear._resample(x, fs0) if fs0 != FS else x
if len(x16) > 4 * FS:
    x16 = x16[:4 * FS]
print('SRC|%s|%dHz->%d|dur=%.2fs' % (os.path.basename(cand), fs0, FS, len(x16) / float(FS)))

rng = np.random.RandomState(20261216)
def noise(sec):
    n = int(round(sec / BLK)) * B   # 取整到整块，避免波形错位影响真首音对齐
    a = rng.standard_normal(n)
    a = np.diff(np.diff(a, prepend=0), prepend=0)   # 两次差分 -> 能量拉到 4k 以上，模拟底噪频带
    a = a / (np.sqrt((a ** 2).mean()) + 1e-9) * 130.0
    return np.clip(a, -3000, 3000).astype(np.int16)

def blocks(sig):
    return [sig[i:i + B] for i in range(0, len(sig) - B + 1, B)]

def metrics(flat, fs_in=FS):
    rms = float(np.sqrt(np.mean(flat.astype(np.float64) ** 2)))
    sp = np.abs(np.fft.rfft(flat.astype(np.float64) * np.hanning(flat.size)) ** 2)
    fr = np.fft.rfftfreq(flat.size, 1.0 / fs_in)
    tot = float(sp.sum())
    low = 100.0 * float(sp[(fr >= 300) & (fr < 3400)].sum()) / tot if tot > 1e-6 else 0.0
    return rms, low

def truth_onset(bl):
    for i, b in enumerate(bl):
        r, l = metrics(b)
        if r >= 450 and l >= 6.0:
            # 连续两块都算，避免偶发咔哒
            if i + 1 < len(bl):
                r2, l2 = metrics(bl[i + 1])
                if r2 >= 450 and l2 >= 6.0:
                    return i
    return -1

def run(lead_sec):
    sig = np.concatenate([noise(lead_sec), x16, noise(1.6)])
    bl = blocks(sig)
    g = hear.VadGate(block=BLK)
    spoke_at = -1
    for i, b in enumerate(bl):
        r, l = metrics(b)
        g.feed(r, l)
        if g.spoke and spoke_at < 0:
            spoke_at = i
    return sig, bl, g, spoke_at

sig, bl, g, ka = run(1.5)
kt = truth_onset(bl)
vt = kt * BLK
rec('V1', g.spoke and ka >= 0, '真实 wav 回放触发说话 spoke@%.2fs speech_blocks=%d' % ((ka + 1) * BLK, g.speech_blocks))
ok2 = kt >= 0 and g.onset_t <= vt + 1e-6 and (vt - g.onset_t) <= g.pad + 2 * BLK and abs(g.onset_raw - vt) <= g.pad + 2 * BLK
rec('V2', ok2, 'onset_raw=%.3f 真实首音=%.3f 差=%.1f块（在 pad=%.0fms 覆盖内即算捡回首音）' % (g.onset_raw, vt, (g.onset_raw - vt) / BLK, g.pad * 1000))
ok3 = abs(g.onset_t - max(0.0, g.onset_raw - g.pad)) < 1e-6 and g.onset_t <= vt + 1e-6 and (vt - g.onset_t) <= g.pad + 2 * BLK
rec('V3', ok3, 'pad=%.2fs onset_t=%.3f（首音前 %.0fms，落在 PAD 回退内）' % (g.pad, g.onset_t, (vt - g.onset_t) * 1000))
raw = np.concatenate(bl)
tr = hear.trim_to_onset(raw, FS, g)
s0 = int(round(g.onset_t * FS))
ok4 = len(tr) == len(raw) - s0 and np.array_equal(tr, raw[s0:]) and s0 <= kt * B and (kt * B - s0) <= int((g.pad + 2 * BLK) * FS)
rec('V4', ok4, 'trim 起点=%d 采样(%.3fs) 首音块起点=%d 差=%d 样本，裁后长度=%.2fs' % (s0, s0 / float(FS), kt * B, kt * B - s0, len(tr) / float(FS)))

# V5：live 缓冲模拟（与 record_with_vad 同逻辑）
pre_blocks = int(float(hear.VAD_PAD) / BLK) + int(float(hear.VAD_MIN_SPEECH) / BLK) + 3
prebuf = []
g2 = hear.VadGate(block=BLK)
start_block = -1
for i, b in enumerate(bl):
    r, l = metrics(b)
    g2.feed(r, l)
    prebuf.append(i)
    if len(prebuf) > pre_blocks:
        prebuf.pop(0)
    if g2.spoke:
        elapsed = (i + 1) * BLK
        gi = hear.preroll_cut(len(prebuf), elapsed, g2.onset_t, BLK)
        start_block = prebuf[gi]
        fed_blocks = prebuf[gi:]
        break
exp = int(g2.onset_t / BLK + 1e-9)
ok5 = (start_block >= 0 and abs(start_block - exp) <= 1 and start_block <= kt and (kt - start_block) * BLK <= g2.pad + 2 * BLK
       and fed_blocks[-1] == ka and len(set(fed_blocks)) == len(fed_blocks))
rec('V5', ok5, 'prebuf=%d块 确认@%.2fs 首喂块=%d(期望%d) 未早于裁剪点/未晚于首音块%d' % (pre_blocks, (ka + 1) * BLK, start_block, exp, kt))

# V6：前导静音从 1.5s 拉到 2.5s，onset_t 与真首音同向后移约 1s
sig2, bl2, g3, ka2 = run(2.5)
kt2 = truth_onset(bl2)
shift_onset = g3.onset_t - g.onset_t
ok6 = abs(shift_onset - 1.0) <= 2 * BLK and g3.spoke and abs(g3.onset_raw - kt2 * BLK) <= 3 * BLK
rec('V6', ok6, '前导+1s: onset_t %.3f->%.3f 位移=%.3fs 真首音位移=%.3fs' % (g.onset_t, g3.onset_t, shift_onset, kt2 * BLK - vt))

# V7：回归老判据
ok7 = True; detail = []
for nm in ('首音前置判据.py', '尾音保护判据.py'):
    p = subprocess.run([sys.executable, '-X', 'utf8', os.path.join(r'F:\Daodao\tools\语音', nm)], capture_output=True, text=True, encoding='utf-8', errors='replace')
    out = (p.stdout or '') + (p.stderr or '')
    last = [l for l in out.splitlines() if '|PASS' in l or '|FAIL' in l]
    ok = ('FAIL' not in out) and p.returncode == 0
    ok7 = ok7 and ok
    detail.append('%s:%s' % (nm.replace('.py', ''), (last[-1] if last else 'rc=%d' % p.returncode)))
rec('V7', ok7, ' / '.join(detail))

npass = sum(1 for x_ in res if x_); nfail = len(res) - npass
print('REAL|n=%d|pass=%d|fail=%d|%s' % (len(res), npass, nfail, 'PASS' if nfail == 0 else 'FAIL'))
sys.exit(0 if nfail == 0 else 1)
