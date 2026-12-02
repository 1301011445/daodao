# 第5类 · Whisper / sherpa-onnx / Vosk：听得清、断得准、不乱醒

日期：2026-12-02　轮次：第 5 类（首轮判据）
脚本：`F:\Daodao\tools\语音\识别判据.py`（v0.1，7 条）　真跑：`ASR|n=7|pass=7|fail=0|PASS`

## 一、三个来源

1. **Silero VAD 官方包说明（PyPI，官方一手）** — 16 kHz 与 8 kHz 两档，512 样本 = 32 ms 一块，MIT 授权，JIT 模型约 2 MB，单线程每块 <1 ms。
   https://pypi.org/project/silero-vad/
2. **arXiv 2610.14607《Window Size Matters: Benchmarking Voice Activity Detectors in Noise》** — 在 2,214 条噪声语句、-5～20 dB 六档 SNR 上，Silero 只在原生 32 ms 窗口附近保持水准（AUC 约 0.91），切到 20 ms 掉到 0.63；TEN VAD 对 20/30/40/50 ms 都不敏感（0.916–0.919）。
   https://arxiv.org/pdf/2610.14607.pdf
3. **Qualcomm AI Hub · Silero-VAD 模型卡（专业厂商技术页）** — 输入分辨率 512 samples（16 kHz 下 32 ms）、仅支持 16000 Hz、0.24M 参数、2.27 MB。
   https://aihub.qualcomm.com/models/silero_vad

三源交叉后能落到一句话：**分析窗必须和模型训练域一样（16 kHz / 32 ms），断句靠「最短语音段 + 收尾静音 + 迟滞门限」三件套，唤醒之前先过能量门。**

## 二、判据表（7 条，脚本可判）

| 编号 | 判据 | 阈值 | 依据 | 本机实测 |
|---|---|---|---|---|
| V1 | 分析窗对齐 | 16 kHz 且 512 样本（32 ms±16） | 源 1/2/3 一致 | fs=16000、win=0.032s → 512 |
| V2 | 最短语音段 | 0.20–0.30 s | sherpa 默认 0.25、B 源「短碎块当噪声」 | 0.25 s |
| V3 | 收尾静音 | 0.30–0.50 s | sherpa min_silence 0.5 / silero 100 ms 取中段 | 0.45 s |
| V4 | 双门限迟滞 | ON > OFF 且差 ≥50 | 源 1 的 threshold / neg_threshold 配对 | 400 / 300，差 100 |
| V5 | 频带占比门限 | 300–3400 Hz 占比 ON ≥3.5%，OFF < ON | 人声 7–10% vs 底噪 2–3% | 4.0% / 3.0% |
| V6 | 唤醒链路顺序 | 能量门限判定在 `IsWakeCall` 之前；倍数 1.5–2.0；夹 120–600 | 空调/键盘不得唤醒 | 顺序 True、1.7 倍、夹持齐 |
| V7 | 模型在位 | Vosk 模型 ≥50 MB | 离线识别前提 | 65.1 MB |

真跑输出（原样）：

```
  PASS V1 分析窗 512 样本@16k(32ms)  fs=16000 win=0.032s → 512 样本
  PASS V2 最短语音段 0.20-0.30s  min_speech=0.25s
  PASS V3 收尾静音 0.30-0.50s  stop_sil=0.45s
  PASS V4 迟滞 ON>OFF 且差>=50  ON=400 OFF=300 差=100
  PASS V5 频带占比门限 ON>=3.5 且 OFF<ON  ON_LOW=4.0% OFF_LOW=3.0%
  PASS V6 先过能量门限再判唤醒词  gate 在 IsWakeCall 前=True 倍数=1.7 夹120-600=True
  PASS V7 Vosk 模型在位且 >=50MB  voskmodel 65.1 MB
ASR|n=7|pass=7|fail=0|PASS
```

## 三、应用到自身（本轮真改的）

1. **改检查流程**：新增 `tools\语音\识别判据.py`，把「32 ms 窗 / 0.25 s 最短段 / 0.45 s 收尾 / 迟滞 100 / 频带 4%–3% / 唤醒门限顺序」固化成 7 条数字，不再靠「听着还行」。
2. **改判据口径**：V3 收尾静音从「凭感觉 0.6」收到 0.30–0.50 区间判定 —— `hear.py` 里现在是 0.45，落在区间中段，属于「快一点但不切句」。
3. **改检查流程**：V6 把「先门限后唤醒」写成顺序断言（`i_gate < i_call`），以后谁把 `IsWakeCall` 提到门限之前，脚本立刻红。

## 四、没做的

- **没有真跑 WER**：本轮只做参数一致性，没拿 20 条带噪声的短句跑 Word Error Rate；`voskmodel` 的中文识别精度仍是空白，下一步用 5 条自录短句 + 5 条 SAPI 合成句做基线。
- **没有上神经网络 VAD**：现在用 rms + 频带占比两路「替身」，B 源明确说这种 RMS 基线在噪声里 AUC 只有 0.75–0.77；Silero（2 MB / MIT）接进来是下一步。
- **没有做 RTF**：Vosk 实时率只在旧轮记过 0.002，本轮没重测，跑长句时是否掉帧未验。
- **没做尾部 padding**：silero 的 `speech_pad_ms`（前后各补 30–100 ms）没实现，短促词可能被切头。
- **唤醒词表没量化**：`IsWakeCall` 的误触发率没有数字，只有能量门这一道。

## 五、下一轮

第 5 类二轮：接 Silero ONNX（2 MB）替掉 rms 替身，并用 5 条自录短句量 WER 与 RTF，把 V8「WER ≤5%」、V9「RTF ≤0.5」补进同一脚本。
