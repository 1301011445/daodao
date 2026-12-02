# -*- coding: utf-8 -*-
# 程序版本：v0.1 | 2026-12-02 | 第5类·语音识别与 VAD 判据（Whisper / sherpa-onnx / Vosk）
r"""把「听得清、断得准、不乱醒」变成能跑的数字。

依据（三源，含专业站点/官方一手）：
  1. Silero VAD 官方 PyPI 说明：16 kHz / 8000 Hz，512 样本 = 32 ms 一块，MIT
     https://pypi.org/project/silero-vad/
  2. arXiv 2610.14607《Window Size Matters》：Silero 只在原生 32 ms 窗口附近表现最好，
     20 ms 掉到 0.63 AUC；TEN VAD 对帧长不敏感
     https://arxiv.org/pdf/2610.14607.pdf
  3. Qualcomm AI Hub 的 Silero-VAD 卡：输入 512 samples(32ms@16k)、支持 16000 Hz
     https://aihub.qualcomm.com/models/silero_vad

判据（7 条，全部由本脚本从本机代码算出）：
  V1 分析窗 = 32 ms（512 样本 @16 kHz）—— 对齐 Silero 原生长度
  V2 最短语音段 0.20–0.30 s（挡键盘/碰麦的咔哒）
  V3 收尾静音 0.30–0.50 s（过短会切断句子，过长拖延迟）
  V4 双门限迟滞：ON 门限 > OFF 门限，且差 ≥50（边界不抖）
  V5 频带占比双门限（300–3400 Hz，人声 7–10% / 底噪 2–3%），ON ≥3.5 且 OFF < ON
  V6 唤醒链路顺序：能量门限判定必须在 IsWakeCall 之前（空调声不能把人叫醒）
  V7 Vosk 模型在位且 ≥50 MB

用法：E:\Python313\python.exe -X utf8 F:\Daodao\tools\语音\识别判据.py
"""
import io, os, re, sys

VOICE = r"F:\Daodao\voice.py"
HEAR = r"F:\Daodao\hear.py"
PET = r"F:\Daodao\src\桌面分身\pet.cs"
MODEL = r"F:\Daodao\voskmodel"


def fnum(s, name, default=0.0):
    m = re.search(name + r"\s*=\s*([0-9.]+)", s)
    return float(m.group(1)) if m else default


def main():
    v = io.open(VOICE, encoding="utf-8").read()
    h = io.open(HEAR, encoding="utf-8").read()
    p = io.open(PET, encoding="utf-8").read()
    res = []

    fs = fnum(h, "FS_OUT", 0)
    win = fnum(h, "VAD_WIN", 0)
    samples = fs * win
    res.append(("V1 分析窗 512 样本@16k(32ms)", fs == 16000 and abs(samples - 512) <= 16,
                "fs=%d win=%.3fs → %.0f 样本" % (fs, win, samples)))

    ms = fnum(h, "VAD_MIN_SPEECH", 0)
    res.append(("V2 最短语音段 0.20-0.30s", 0.20 <= ms <= 0.30, "min_speech=%.2fs" % ms))

    sil = fnum(h, "VAD_STOP_SIL", 0)
    res.append(("V3 收尾静音 0.30-0.50s", 0.30 <= sil <= 0.50, "stop_sil=%.2fs" % sil))

    on = fnum(h, "VAD_ON_RMS", 0)
    off = fnum(h, "VAD_OFF_RMS", 0)
    res.append(("V4 迟滞 ON>OFF 且差>=50", on > off and on - off >= 50,
                "ON=%.0f OFF=%.0f 差=%.0f" % (on, off, on - off)))

    onlow = fnum(h, "VAD_ON_LOW", 0)
    offlow = fnum(h, "VAD_OFF_LOW", 0)
    res.append(("V5 频带占比门限 ON>=3.5 且 OFF<ON", onlow >= 3.5 and offlow < onlow,
                "ON_LOW=%.1f%% OFF_LOW=%.1f%%" % (onlow, offlow)))

    i_gate = p.find("if (rms < gate) continue;")
    i_call = p.find("if (IsWakeCall(heard)) HitWake();")
    m17 = re.search(r"double gate = wakeFloor \* ([0-9.]+);", p)
    mult = float(m17.group(1)) if m17 else 0.0
    clamp_ok = bool(re.search(r"if \(gate < 120\) gate = 120;", p)) and \
               bool(re.search(r"if \(gate > 600\) gate = 600;", p))
    order_ok = 0 <= i_gate < i_call
    res.append(("V6 先过能量门限再判唤醒词", order_ok and 1.5 <= mult <= 2.0 and clamp_ok,
                "gate 在 IsWakeCall 前=%s 倍数=%.1f 夹120-600=%s" % (order_ok, mult, clamp_ok)))

    size = 0
    if os.path.isdir(MODEL):
        for r, _d, fs2 in os.walk(MODEL):
            for f in fs2:
                try:
                    size += os.path.getsize(os.path.join(r, f))
                except OSError:
                    pass
    mb = size / 1048576.0
    res.append(("V7 Vosk 模型在位且 >=50MB", mb >= 50, "%s %.1f MB" % (os.path.basename(MODEL), mb)))

    n = len(res)
    ok_n = sum(1 for r in res if r[1])
    for name, ok, ev in res:
        print("  %s %s  %s" % ("PASS" if ok else "FAIL", name, ev))
    print("ASR|n=%d|pass=%d|fail=%d|%s" % (n, ok_n, n - ok_n, "PASS" if ok_n == n else "FAIL"))
    return 0 if ok_n == n else 1


if __name__ == "__main__":
    sys.exit(main())
