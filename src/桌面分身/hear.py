# -*- coding: utf-8 -*-
import sys, os, wave, json, threading, time, queue

BASE = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = r"F:\Daodao\voskmodel"
DEV_CACHE = os.path.join(BASE, "mic_dev.json")

GAIN = 3.5           # 笔记本内置麦本来就小声，先整体抬三倍半
NORM_TARGET_RMS = 6000  # 确认有人说话后，把整体响度拉到这个 rms 附近（比按峰值拉稳）
NORM_MIN_PEAK = 250  # 峰值低于这个当作真没说话，不放大（免得把底噪抬成噪声）
VAD_MIN = 95         # 这个机器底噪 rms 大约 54，门槛压到 95 才不会把正常说话当静音

# 2026-11-25 第5类（Whisper / sherpa-onnx / Vosk）落地：VAD 断句参数
# 来源 snakers4/silero-vad utils_vad.py（threshold 0.5 / min_speech 250ms / min_silence 100ms / speech_pad）
# 与 sherpa-onnx VAD API（window 512 样本、min_silence 0.5s、min_speech 0.25s、max_speech 5s）。
VAD_WIN = 0.032      # 32ms = 512 样本 @16k，对齐 silero 的分析窗
VAD_MIN_SPEECH = 0.25  # 短于 0.25 秒不算一句话（挡住咔哒、键盘、碰麦）
VAD_STOP_SIL = 0.45     # 说完后静音这么久就收尾（比原来 0.6 少 0.15 秒）
VAD_ON_RMS = 400.0      # 入声门限下限
VAD_OFF_RMS = 300.0     # 出声门限下限（迟滞：进来用高门、出去用低门，边界不抖）
VAD_ON_LOW = 4.0        # 300~3400Hz 能量占比：人声 7~10%，底噪 2~3%
VAD_OFF_LOW = 3.0
VAD_TAIL_RATIO = 0.7      # 2026-12-16 第5类三轮：弱尾音下限 = off*0.7（拖音保护）
VAD_TAIL_CAP = 0.30       # 尾音保护上限 0.30 秒，超了照常计静音，防永不收尾
VAD_PAD = 0.16            # 2026-12-16 第5类四轮：首音前置缓冲 speech_pad——起音回退 160ms
                          # 来源 silero utils_vad.py speech_pad_ms（默认 30ms，但 Switchboard 实测建议 100-200ms 才捡得回首音素）

FS_OUT = 16000


def _sd():
    import sounddevice as sd
    return sd


def _cands():
    """列出所有能录的输入设备，带上接口类型，方便挑最灵的那一路。"""
    sd = _sd()
    out = []
    try:
        devs = sd.query_devices()
        apis = sd.query_hostapis()
    except Exception:
        return out
    for i, d in enumerate(devs):
        try:
            if int(d["max_input_channels"]) < 1:
                continue
            api = apis[int(d["hostapi"])]["name"]
            out.append({
                "index": i,
                "name": d["name"],
                "api": api,
                "fs": int(d.get("default_samplerate") or 44100),
            })
        except Exception:
            continue
    return out


def _probe(dev, sec=0.3):
    """录一小段看电平。Windows 上同一支麦克风会挂出 MME/DirectSound/WASAPI 好几路，
    有的路根本没信号（这台机器 MME 那路实测 rms 只有 127），所以必须实测再选。"""
    sd = _sd()
    import numpy as np
    try:
        st = sd.InputStream(device=dev["index"], samplerate=dev["fs"], channels=1,
                            dtype="int16", blocksize=int(dev["fs"] * sec))
        st.start()
        data, _ = st.read(int(dev["fs"] * sec))
        st.stop(); st.close()
        x = data.reshape(-1).astype(np.float64)
        if x.size == 0:
            return 0.0, 0.0
        return float(np.sqrt((x ** 2).mean())), float(np.abs(x).max())
    except Exception:
        return -1.0, -1.0


def pick_device(force=False):
    """选一路真能收到声音的麦克风，结果缓存下来，避免每次开机都试一遍。"""
    cands = _cands()
    if not cands:
        return None, FS_OUT

    cached = None
    try:
        if os.path.exists(DEV_CACHE):
            cached = json.load(open(DEV_CACHE, "r", encoding="utf-8"))
    except Exception:
        cached = None
    if cached and not force:
        for c in cands:
            if c["name"] == cached.get("name") and c["api"] == cached.get("api"):
                return c["index"], c["fs"]

    best = None
    best_score = -1.0
    for c in cands:
        rms, peak = _probe(c)
        if rms < 0:
            continue
        score = rms + peak * 0.02
        if score > best_score:
            best_score = score
            best = c
    if best is None:
        return None, FS_OUT
    try:
        json.dump({"name": best["name"], "api": best["api"], "index": best["index"]},
                  open(DEV_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    except Exception:
        pass
    return best["index"], best["fs"]


def _resample(x, fs_in, fs_out=FS_OUT):
    import numpy as np
    if fs_in == fs_out or x.size == 0:
        return x
    n = int(round(x.size * fs_out / float(fs_in)))
    if n <= 0:
        return x
    t_in = np.arange(x.size, dtype=np.float64)
    t_out = np.linspace(0, x.size - 1, n, dtype=np.float64)
    return np.interp(t_out, t_in, x).astype(np.int16)


def _load_model(box, ready):
    """后台线程先把识别模型读进内存。读模型要两秒，正好和你说这句话的时间重叠。"""
    try:
        from vosk import Model, KaldiRecognizer, SetLogLevel
        SetLogLevel(-1)
        m = Model(MODEL_DIR)
        box["rec"] = KaldiRecognizer(m, FS_OUT)
        box["rec"].SetWords(False)
    except Exception as e:
        box["err"] = repr(e)
    finally:
        ready.set()


class VadGate(object):
    """2026-11-25 落地：silero/sherpa 式端点检测（双门限 + 自适应噪声底 + 最短语音）。

    与 silero-vad 的对应关系：
    - threshold 0.5 这类置信门限 -> 这里用 rms + 频带占比两路替身（没有神经网络也得有同等语义）
    - min_speech_duration 250ms -> VAD_MIN_SPEECH，挡住咔哒
    - min_silence_duration -> VAD_STOP_SIL，决定"说完了"多快收尾
    - 双门限迟滞，等价于 sherpa 的 threshold 与 neg_threshold 配对
    """

    def __init__(self, block=VAD_WIN, sil_sec=VAD_STOP_SIL, min_speech=VAD_MIN_SPEECH,
                 thresh=None, pad=None):
        self.block = float(block)
        self.pad = VAD_PAD if pad is None else float(pad)   # 第5类四轮：首音前置缓冲（秒）
        self.onset_raw = 0.0      # 首个被确认的语音块起点（未回退）
        self.sil_sec = float(sil_sec)
        self.min_speech = float(min_speech)
        self.thresh = thresh
        self.floor = 0.0          # 噪声底，慢跟
        self.voiced = False
        self.spoke = False        # 已经确认听见过一句真语音
        self.sil_blocks = 0
        self.speech_blocks = 0
        self.onset_t = 0.0
        self.tail_blocks = 0      # 拖音保护已用块数
        self.t = 0.0

    def on_thresh(self):
        if self.thresh is not None:
            return float(self.thresh), float(self.thresh) * 0.8
        on = max(VAD_ON_RMS, self.floor * 2.2)
        off = max(VAD_OFF_RMS, self.floor * 1.6)
        if on > 900.0:
            on = 900.0
        if off > 700.0:
            off = 700.0
        return on, off

    def feed(self, rms, low_pct=None):
        """喂一个 32ms 块，返回这次的判定。"""
        on, off = self.on_thresh()
        rms = float(rms or 0.0)
        band = True if self.thresh is not None else (low_pct is None or float(low_pct) >= VAD_ON_LOW)
        band_off = True if self.thresh is not None else (low_pct is None or float(low_pct) >= VAD_OFF_LOW)
        if self.voiced:
            still = rms >= off and band_off
        else:
            still = rms >= on and band
        self.voiced = still
        if still:
            self.sil_blocks = 0
            self.tail_blocks = 0
            self.speech_blocks += 1
            if self.speech_blocks * self.block >= self.min_speech:
                if not self.spoke:
                    self.onset_raw = self.t - self.speech_blocks * self.block
                    # 第5类四轮：起音回退 pad 秒，最多回退到 0；只记一次，后续再说也不改
                    self.onset_t = max(0.0, self.onset_raw - self.pad)
                self.spoke = True
        else:
            self.speech_blocks = 0
            # 2026-12-16 第5类三轮：尾音保护（hangover）。说完后衰减中的弱尾音
            # （rms 落在 [off*0.7, off) 且仍在人声频带）不算静音，最多保 VAD_TAIL_CAP 秒，
            # 防止拖长的尾字被 0.45s 静音门一刀切掉；超过上限照常计静音，不会永不收尾。
            weak_tail = (self.spoke and band_off
                         and rms >= VAD_OFF_RMS * VAD_TAIL_RATIO and rms < off
                         and self.tail_blocks * self.block < VAD_TAIL_CAP)
            if weak_tail:
                self.tail_blocks += 1
            else:
                self.sil_blocks += 1
                # 噪声底只从"不在说话、也不是拖音"的块学，慢跟（τ≈10 块≈0.32s）；
                # 拖音块 rms 在 210~300，若拿来学底噪会把 off 顶到 400，保护立刻失效
                if rms > 0:
                    self.floor = rms if self.floor <= 0 else (self.floor * 0.9 + rms * 0.1)
        self.t += self.block
        return self.voiced

    def should_stop(self, elapsed=None):
        """必须真听见过一句话，且静音够久、录够 0.5 秒，才允许收尾。"""
        el = self.t if elapsed is None else elapsed
        return (self.spoke and self.sil_blocks * self.block >= self.sil_sec and el > 0.5)


def trim_to_onset(raw, fs_in, gate):
    """第5类四轮：按 gate.onset_t（已回退 VAD_PAD）裁掉起音前的底噪，返回裁剪后的 int16 数组。

    只裁时间轴前端、不碰 live 喂流；gate 没确认说话就原样返回。
    """
    if raw is None or len(raw) == 0 or not getattr(gate, 'spoke', False):
        return raw
    s0 = max(0, min(len(raw), int(round(gate.onset_t * fs_in))))
    return raw[s0:]


def preroll_cut(buf_n, elapsed, onset_t, block):
    """第5类五轮：live 喂流要追回的块数——缓冲 buf_n 块（最右端时间=elapsed），
    从缓冲里的哪一个下标开始喂（0=最旧）。返回 buf_n 表示不用喂任何旧块。"""
    if buf_n <= 0:
        return 0
    back = int(round((float(elapsed) - float(onset_t)) / float(block)))
    idx = buf_n - back
    if idx < 0:
        idx = 0
    if idx > buf_n:
        idx = buf_n
    return idx


def record_with_vad(max_sec, out_wav, fs=None, block=VAD_WIN, sil_sec=VAD_STOP_SIL, thresh=None,
                    live_rec=None):
    """边录边判断：说完了（静音 0.6 秒）就提前停，最多录 max_sec 秒。

    v24 改动：
    1) 先实测各路麦克风电平再选一路（默认的 MME 那路常是哑的，录进去只有底噪，
       识别结果就是空的——用户说的"录不进声音"）；
    2) 录音同时把已到的声音喂给识别引擎，说完时基本已经认完，不用再等几秒；
    3) 按设备原生采样率采集，存盘前重采样到 16k，按峰值归一化。
    """
    sd = _sd()
    import numpy as np

    if fs is None:
        dev_index, fs_in = pick_device()
    else:
        dev_index, fs_in = None, fs

    def _open(dev):
        return sd.InputStream(device=dev, samplerate=fs_in, channels=1, dtype="int16",
                              blocksize=int(fs_in * block))

    try:
        stream = _open(dev_index)
    except Exception:
        # 缓存里那一路已经不在了，重新挑
        dev_index, fs_in = pick_device(force=True)
        stream = _open(dev_index)
    stream.start()

    chunks = []
    fed = 0
    # 第5类五轮：说话确认前不再把所有块从 t=0 直接喂给识别器，
    # 先留在 prebuf 里；gate.spoke 一置真，就从 onset_t（已含 VAD_PAD 回退）那一块开始喂。
    # 缓冲要盖住：首音回退 pad + 确认说话所需 min_speech + 1 块余量（实测 prebuf 不够会丢掉首块）
    pre_blocks = int(float(getattr(VadGate, 'PAD', 0.16)) / block) + int(float(VAD_MIN_SPEECH) / block) + 3
    prebuf = []
    live_started = [False]
    gate = VadGate(block=block, sil_sec=sil_sec, thresh=thresh)
    sil_blocks = 0
    need_sil = max(1, int(sil_sec / block))
    elapsed = 0.0
    floor_est = None
    spoke = False
    speech_peak = 0.0
    feed_err = [None]
    feed_q = queue.Queue()

    def _feeder():
        # 识别放到后台线程吃：主循环只管录，不能被解码拖住，
        # 否则音画/录音的时序都会往后拖，"说完了还在等"就是这么来的
        while True:
            item = feed_q.get()
            if item is None:
                return
            try:
                rec = live_rec.get("rec") if live_rec else None
                if rec is None and live_rec:
                    # 第5类六轮：模型没读好时不轮询（旧 sleep(0.02) 重看一次就丢块），
                    # 改为等 ready 事件（最多 3s）；等到了照常喂，一块不丢
                    ev = live_rec.get("ready")
                    if ev is not None:
                        ev.wait(3.0)
                    else:
                        time.sleep(0.05)
                    rec = live_rec.get("rec")
                if rec is not None:
                    rec.AcceptWaveform(item.tobytes())
            except Exception as e:
                feed_err[0] = repr(e)

    feeder = None
    if live_rec is not None:
        feeder = threading.Thread(target=_feeder)
        feeder.daemon = True
        feeder.start()
    try:
        while elapsed < max_sec:
            data, overflowed = stream.read(int(fs_in * block))
            flat = data.reshape(-1)
            rms_raw = float(np.sqrt(np.mean(flat.astype(np.float64) ** 2))) if flat.size else 0.0
            chunks.append(flat)
            # 不再靠"比底噪响多少倍"判说话：这台机器的底噪（风扇+扬声器余音）
            # rms 就有两百多，和人说话只差三四倍，用相对门槛要么一直判在说话
            #（录满 max_sec，反馈就很慢），要么把话切掉。
            # 改成看频带分布：人声能量集中在 300~3400Hz（实测占比 7~10%），
            # 底噪集中 4k 以上（300~3400 只占 2~3%）。
            low_pct = 0.0
            if flat.size:
                sp = np.abs(np.fft.rfft(flat.astype(np.float64) * np.hanning(flat.size)) ** 2)
                fr = np.fft.rfftfreq(flat.size, 1.0 / fs_in)
                tot = float(sp.sum())
                if tot > 1e-6:
                    low_pct = 100.0 * float(sp[(fr >= 300) & (fr < 3400)].sum()) / tot
            # 2026-11-25：判定交给 VadGate（双门限 + 噪声底 + 最短语音），
            # 不再是"400 与 4% 的单门限，响一下就算说过话"
            voiced = gate.feed(rms_raw, low_pct)
            sil_blocks = gate.sil_blocks
            spoke = gate.spoke
            if voiced and rms_raw > speech_peak:
                speech_peak = rms_raw
            elapsed += block
            # 边录边认：先丢进队列，后台线程按顺序喂，读好模型之前的音频也不会漏
            if feeder is not None:
                if not live_started[0]:
                    prebuf.append(flat)
                    if len(prebuf) > pre_blocks:
                        prebuf.pop(0)
                    if gate.spoke:
                        gi = preroll_cut(len(prebuf), elapsed, gate.onset_t, block)
                        for b in prebuf[gi:]:
                            feed_q.put(_resample(b, fs_in))
                        live_started[0] = True
                        prebuf = []
                else:
                    feed_q.put(_resample(flat, fs_in))
            if os.environ.get("HEAR_DEBUG"):
                sys.stderr.write("DBG t=%.2f rms=%.0f low=%.1f%% peak=%.0f sil=%d spoke=%s\n"
                                 % (elapsed, rms_raw, low_pct, speech_peak, sil_blocks, spoke))
            # 必须真的听见过说话才允许"静音收尾"，否则一开场就停
            if gate.should_stop(elapsed):
                break
    finally:
        stream.stop()
        stream.close()
        if feeder is not None:
            feed_q.put(None)
            feeder.join(20)

    raw = np.concatenate(chunks) if chunks else np.zeros(0, dtype=np.int16)
    raw = trim_to_onset(raw, fs_in, gate)   # 第5类四轮：wav 从 起音-VAD_PAD 开始
    audio = _resample(raw.astype(np.int16), fs_in)

    # 到底有没有人说话：全程峰值只有底噪的 1.8 倍以内，就当没出声，不放大
    speech = False
    if raw.size:
        blk = int(fs_in * block)
        pk = [float(np.abs(raw[i:i + blk]).max()) for i in range(0, raw.size, blk) if raw[i:i + blk].size]
        floor_pk = min(pk) if pk else 0.0
        speech = float(np.abs(raw).max()) > max(700.0, floor_pk * 1.8)

    if audio.size:
        # 先按固定倍数抬，确认有人说话再按"响度"拉齐：按 rms 拉比按峰值拉更稳，
        # 峰值只被少数几声咔哒占着的时候，按峰值归一化反而让正常说话还是很小声
        audio = audio.astype(np.float32) * GAIN
        if speech:
            rms = float(np.sqrt((audio ** 2).mean()))
            k = min(NORM_TARGET_RMS / max(rms, 1.0), 12.0)
            if k > 1.0:
                audio = audio * k
        peak = float(np.abs(audio).max())
        if peak > 30000.0:
            # 软限幅，硬裁会把语音削成方波，识别更差
            audio = 30000.0 * np.tanh(audio / 30000.0)
        audio = np.clip(audio, -32768.0, 32767.0).astype(np.int16)
    else:
        audio = np.zeros(0, dtype=np.int16)

    # 边录边认没喂完的尾巴（模型录完才读好的情况），这里一次补齐
    if live_rec is not None and feed_err[0] is None:
        rec = live_rec.get("rec")
        if live_started[0]:
            tail_from = len(chunks)   # live 路已从裁剪点起全喂过，尾巴不再重喂
        elif gate.spoke:
            tail_from = min(len(chunks), int(round(max(0.0, gate.onset_t) / block)))
        else:
            tail_from = len(chunks)
        fed = tail_from
        if rec is not None and fed < len(chunks):
            try:
                for c in chunks[fed:]:
                    rec.AcceptWaveform(_resample(c, fs_in).tobytes())
            except Exception as e:
                feed_err = repr(e)

    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(FS_OUT)
        w.writeframes(audio.tobytes())

    return audio


def recognize(wav_path, fs=FS_OUT):
    from vosk import Model, KaldiRecognizer, SetLogLevel
    SetLogLevel(-1)
    model = Model(MODEL_DIR)
    rec = KaldiRecognizer(model, fs)
    rec.SetWords(False)
    with wave.open(wav_path, "rb") as w:
        while True:
            data = w.readframes(4000)
            if not data:
                break
            rec.AcceptWaveform(data)
    res = json.loads(rec.FinalResult())
    return res.get("text", "")


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    if len(sys.argv) > 1 and sys.argv[1] == "--level":
        secs = float(sys.argv[2]) if len(sys.argv) > 2 else 3.0
        wav = os.path.join(BASE, "mic_level.wav")
        t0 = time.time()
        dev_index, fs_in = pick_device()
        audio = record_with_vad(secs, wav, thresh=160)
        import numpy as np
        rms = float(np.sqrt(np.mean(audio.astype(np.float64) ** 2))) if audio.size else 0.0
        peak = int(np.abs(audio.astype(np.int32)).max()) if audio.size else 0
        print("LEVEL|rms=%d|peak=%d|sec=%.1f|gain=%.1f|fs=%d|dev=%s|ms=%d"
              % (rms, peak, audio.size / float(FS_OUT), GAIN, fs_in, dev_index,
                 int((time.time() - t0) * 1000)))
        return

    max_sec = float(sys.argv[1]) if len(sys.argv) > 1 else 8.0
    out_wav = sys.argv[2] if len(sys.argv) > 2 else os.path.join(BASE, "heard.wav")

    # 模型在后台读，别等到你说完才开始算
    box = {}
    ready = threading.Event()
    box["ready"] = ready          # 第5类六轮：喂流线程等这个事件，不再 sleep(0.02) 轮询
    th = threading.Thread(target=_load_model, args=(box, ready))
    th.setDaemon(True)
    th.start()

    record_with_vad(max_sec, out_wav, live_rec=box)
    ready.wait(3.0)
    if box.get("err"):
        sys.stderr.write("ERR " + box["err"] + "\n")
        sys.exit(2)
    rec = box.get("rec")
    if rec is None:
        text = recognize(out_wav)
    else:
        text = json.loads(rec.FinalResult()).get("text", "")
    print(text)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        sys.stderr.write("ERR " + repr(e) + "\n")
        sys.exit(2)
