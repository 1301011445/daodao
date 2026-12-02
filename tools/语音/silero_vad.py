"""Silero VAD (ONNX) 最小封装 —— 供 道 的语音收尾判定使用。

模型：tools/语音/silero_vad.onnx（snakers4/silero-vad v5 结构）
输入 input[1,512] float32 / state[2,1,128] / sr int64(16000)
输出 output[1,1] 概率 / stateN[2,1,128]
口径：16k、窗 512 样本（32ms）、跳步=窗长（不重叠）、起 0.5 / 收 0.35 迟滞。
"""
import wave
import numpy as np
import onnxruntime as ort

WIN = 512          # 16kHz 下的 32ms 窗
CTX = 64           # v5 ONNX 需要上一段尾部 64 样本作为上下文
SR = 16000
TH_ON = 0.5
TH_OFF = 0.35


def read_wav16(path):
    with wave.open(path, 'rb') as w:
        ch, sw, sr, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(n)
    if sw != 2:
        raise ValueError('need 16-bit pcm, got %d bytes' % sw)
    a = np.frombuffer(raw, dtype='<i2').astype(np.float32) / 32768.0
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1)
    if sr != SR:
        raise ValueError('need 16k, got %d' % sr)
    return a


class SileroVAD:
    def __init__(self, model_path):
        so = ort.SessionOptions()
        so.intra_op_num_threads = 1
        self.sess = ort.InferenceSession(model_path, sess_options=so,
                                         providers=['CPUExecutionProvider'])
        names = [i.name for i in self.sess.get_inputs()]
        self.inp, self.state, self.sr = names[0], names[1], names[2]
        self.reset()

    def reset(self):
        self.st = np.zeros((2, 1, 128), dtype=np.float32)
        self.ctx = np.zeros(CTX, dtype=np.float32)   # v5 结构需要 64 样本上下文

    def prob(self, chunk):
        buf = np.concatenate([self.ctx, chunk.astype(np.float32)])
        p, self.st = self.sess.run(None, {
            self.inp: buf.reshape(1, -1),
            self.state: self.st,
            self.sr: np.array(SR, dtype=np.int64)})
        self.ctx = buf[-CTX:]
        return float(p[0][0])

    def probs(self, audio):
        self.reset()
        n = len(audio) // WIN
        return [self.prob(audio[i * WIN:(i + 1) * WIN]) for i in range(n)]

    def segments(self, audio, min_on_frames=4, min_off_frames=9):
        """迟滞分段：连续 min_on_frames 帧过 0.5 判起，连续 min_off_frames 帧低于 0.35 判收。"""
        ps = self.probs(audio)
        segs, on, hi, lo = [], -1, 0, 0
        for i, p in enumerate(ps):
            if p >= TH_ON:
                hi += 1; lo = 0
            else:
                lo += 1
                if p < TH_OFF:
                    hi = 0
            if on < 0 and hi >= min_on_frames:
                on = i - min_on_frames + 1
            elif on >= 0 and lo >= min_off_frames:
                segs.append((on * WIN / SR, i * WIN / SR))
                on = -1; hi = 0; lo = 0
        if on >= 0:
            segs.append((on * WIN / SR, len(ps) * WIN / SR))
        return segs
