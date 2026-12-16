# -*- coding: utf-8 -*-
"""第5类六轮 判据：_feeder 等模型 ready 事件（不再 sleep(0.02) 轮询丢块）+ 尾部补喂开关。
R1 静态：_feeder 里不再有 sleep(0.02)，改成 ev.wait(；R2 box["ready"]=ready 已接线；
R3 行为：慢模型（说话确认后 0.2s 才读完模型）真实 TTS 回放，live 喂流从裁剪点起一块不丢；
R4 live_started 时尾部补喂分支的 feed_err[0] 判定（列表永假已修）；
R5 回归：首音实录判据 V1-V7。
"""
import os, sys, io, re, time, wave, threading, subprocess
import numpy as np
HERE = r'F:\Daodao\tools\语音'
SRC = r'F:\Daodao\src\桌面分身'
sys.path.insert(0, SRC)
import hear
FS = 16000; BLK = hear.VAD_WIN; B = int(FS * BLK)
res = []
def rec(k, ok, msg):
    res.append(ok); print('%s|%s|%s' % (k, 'PASS' if ok else 'FAIL', msg))

srcTxt = io.open(os.path.join(SRC, 'hear.py'), encoding='utf-8').read()
m = re.search(r'def _feeder\(\):(.*?)\n    feeder = None', srcTxt, re.S)
feeder = m.group(1) if m else ''
rec('R1', ('time.sleep(0.02)' not in feeder) and ('ev.wait(3.0)' in feeder),
    'feeder 不再 sleep(0.02) 轮询，改为 ev.wait(3.0)')
rec('R2', 'box["ready"] = ready' in srcTxt and '_load_model(box, ready)' in srcTxt,
    'main() 把 ready 事件挂到 box 里')
ok4 = 'feed_err[0] is None' in srcTxt and 'feed_err is None' not in srcTxt
rec('R4', ok4, '尾部补喂判定改为 feed_err[0] is None（旧写法列表永假）')

cand = os.path.join(os.environ.get('TEMP', r'C:\Users\LDY\AppData\Local\Temp'), 'daovoice', '2063464028.wav')
w = wave.open(cand, 'rb'); fs0 = w.getframerate(); n = w.getnframes()
x = np.frombuffer(w.readframes(n), dtype=np.int16).copy(); w.close()
x16 = hear._resample(x, fs0) if fs0 != FS else x
if len(x16) > 4 * FS: x16 = x16[:4 * FS]
rng = np.random.RandomState(20261216)
def noise(sec):
    n = int(round(sec / BLK)) * B
    a = rng.standard_normal(n)
    a = np.diff(np.diff(a, prepend=0), prepend=0)
    a = a / (np.sqrt((a ** 2).mean()) + 1e-9) * 130.0
    return np.clip(a, -3000, 3000).astype(np.int16)
sig = np.concatenate([noise(0.5), x16, noise(1.6)])
bl = [sig[i:i + B] for i in range(0, len(sig) - B + 1, B)]

def metrics(flat):
    rms = float(np.sqrt(np.mean(flat.astype(np.float64) ** 2)))
    sp = np.abs(np.fft.rfft(flat.astype(np.float64) * np.hanning(flat.size)) ** 2)
    fr = np.fft.rfftfreq(flat.size, 1.0 / FS)
    tot = float(sp.sum())
    low = 100.0 * float(sp[(fr >= 300) & (fr < 3400)].sum()) / tot if tot > 1e-6 else 0.0
    return rms, low
kt = -1
for i, b in enumerate(bl):
    r, l = metrics(b)
    if r >= 450 and l >= 6.0 and i + 1 < len(bl):
        r2, l2 = metrics(bl[i + 1])
        if r2 >= 450 and l2 >= 6.0:
            kt = i; break

class FakeStream:
    def __init__(self, **kw):
        self.i = 0; self.total = 0
    def start(self): pass
    def read(self, n):
        if self.i >= len(bl):
            return np.zeros(n, np.int16), False
        b = bl[self.i]; self.i += 1; self.total += 1
        return b, False
    def stop(self): pass
    def close(self): pass
class FakeSD:
    InputStream = FakeStream
state = {}
hear._sd = lambda: FakeSD

class FakeRec:
    def __init__(self): self.samples = 0; self.calls = []
    def AcceptWaveform(self, data):
        self.samples += len(data) // 2
        if len(self.calls) < 1: self.calls.append(len(data) // 2)

box = {"rec": None, "ready": threading.Event()}
fr = FakeRec()
# 记录 FakeStream 实例读取块数：换一个能回传实例的工厂
inst = []
class FS2(FakeStream):
    def __init__(self, **kw):
        FakeStream.__init__(self, **kw); inst.append(self)
FakeSD.InputStream = FS2

# 慢模型：1.05s 后模型才读好（说话首音 0.5s，确认约 0.8s，中间有 ~0.25s 的块在旧版会被 sleep 轮询丢掉）
def ready_later():
    box["rec"] = fr
    box["ready"].set()
t0 = time.time()
tm = threading.Timer(1.05, ready_later); tm.start()
outw = os.path.join(os.environ.get('TEMP', r'C:\Users\LDY\AppData\Local\Temp'), 'daovoice_ready_test.wav')
audio = hear.record_with_vad(6.0, outw, fs=FS, live_rec=box)
tm.join()
n_read = inst[0].total
fed_blocks = fr.samples // B
cutoff = n_read - fed_blocks
ok3 = (kt >= 0 and fr.samples % B == 0 and fed_blocks > 0 and 0 <= cutoff <= kt and (kt - cutoff) <= int(hear.VAD_PAD / BLK) + 3)
rec('R3', ok3, '慢模型1.05s就绪: 读块=%d 喂块=%d 首喂块=%d 真首音块=%d 丢块=0(末块对齐%d)' % (n_read, fed_blocks, cutoff, kt, fr.samples % B))

p = subprocess.run([sys.executable, '-X', 'utf8', os.path.join(HERE, '首音实录判据.py')], capture_output=True, text=True, encoding='utf-8', errors='replace')
last = [l for l in (p.stdout or '').splitlines() if l.startswith('REAL|')]
rec('R5', bool(last) and 'FAIL' not in last[-1] and 'PASS' in last[-1], '回归 首音实录判据: ' + (last[-1] if last else 'NO_OUTPUT'))

print('READY|n=%d|pass=%d|fail=%d|%s' % (len(res), sum(res), len(res) - sum(res), 'PASS' if all(res) else 'FAIL'))
sys.exit(0 if all(res) else 1)
