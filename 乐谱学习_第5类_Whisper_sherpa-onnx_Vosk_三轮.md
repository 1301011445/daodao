# 第5类三轮 · Whisper / sherpa-onnx / Vosk：VAD 尾音保护（hangover / 端点包络）

日期：2026-12-16　轮次：第 5 类三轮（不在首轮/二轮重复：首轮讲门限参数，二轮讲 Silero ONNX 与 RTF，本轮讲**说完后的尾音包络**）
脚本：`F:\Daodao\tools\语音\尾音保护判据.py`（H1–H6，7 个检查点）

## 一、来源（≥3，含专业站点）

1. **sherpa-onnx 官方 C API 头文件（一手源码）** — `SherpaOnnxSileroVadModelConfig`：threshold、min_silence_duration（关段静音）、min_speech_duration（最短段）、window_size 512；超过 max_speech_duration 会临时抬高门限促分裂。
   https://raw.githubusercontent.com/k2-fsa/sherpa-onnx/master/sherpa-onnx/c-api/c-api.h
2. **Silero VAD 官方 utils_vad.py（一手源码）** — `min_silence_duration_ms` 默认 100，`speech_pad_ms` 默认 30：切段后每侧补 30ms 包络，防止首尾音素被切；neg_threshold = max(threshold − 0.15, 0.01)。
   https://raw.githubusercontent.com/snakers4/silero-vad/master/src/silero_vad/utils_vad.py
3. **Switchboard Audio SDK 文档 · SileroVAD Extension（专业音频 SDK 站点）** — 前补 padding 需 100–200ms 补回起音被切的首音素；16k 下 512 采样是唯一受支持帧长，绝不小于 0.3 才测门限。
   https://docs.switchboard.audio/extensions/silero-vad/
4. **Cartesia · Voice activity detection（专业语音厂商技术页，补充）** — min_silence_duration 决定「停顿多久算两段」，speech_pad_ms 保首尾音节存活。
   https://www.cartesia.ai/learn/voice-activity-detection

一句话提炼：**首音靠 padding 补回来，尾音靠「弱尾音不计入静音 + 保护有上限」留住——收尾门限要快，但不能把衰减中的尾字算成静音。**

## 二、判据表（能脚本判）

| 编号 | 判据 | 阈值 | 依据 | 改前 → 改后 |
|---|---|---|---|---|
| H1 | 弱尾音保护：说话后 0.30s 弱尾音（rms 250∈[210,300)、人声频带 5%）不得计静音，收尾推迟 ≈ 尾音长 + 0.45 | 收尾延迟 0.70–0.88s | 源 2/3 的端点 padding 语义 | 0.520s（被切）→ **0.776s PASS** |
| H1b | 真静音不拖延：rms 120（< off×0.7）仍按 0.45s 收尾 | 0.42–0.56s | 收尾延迟不能变差 | 0.488s PASS |
| H2 | 保护有上限：2.0s 持续弱音只保 VAD_TAIL_CAP=0.30s 后照常计静音 | 0.70–0.86s，cap≤0.32 | 防永不收尾 | 0.520s→**0.808s PASS** |
| H3 | 纯底噪（rms 200、low 3.5%）不误说话 | spoke=False 且不收尾 | 首轮 V6 不顺延 | PASS |
| H4 | 频带不对（low 1.0% < OFF_LOW 3.0%）的 250 rms 嗡声不算尾音 | 0.42–0.56s | V5 频带门限 | 0.488s PASS |
| H5 | 参数在位：ratio∈[0.5,0.8]，cap∈[0.20, VAD_STOP_SIL] | 0.70 / 0.30 / 0.45 | 常量可查 | PASS |
| H6 | 首轮 vad_判据.py 回归 | SUMMARY 7/7 bad=0 | 无回归 | PASS |

真跑输出（原样末行）：`TAIL|n=7|pass=7|fail=0|PASS`

## 三、落地（真改到自身）

- 文件 `F:\Daodao\src\桌面分身\hear.py`（备份 `hear.py.bak_20261216_tail`）。
- 新增常量 `VAD_TAIL_RATIO = 0.7`、`VAD_TAIL_CAP = 0.30`；`VadGate.__init__` 增 `tail_blocks`。
- `VadGate.feed()`：`still=False` 分支里，若 `spoke` 且频带命中且 `rms ∈ [VAD_OFF_RMS*0.7, off)` 且 `tail_blocks*block < 0.30` → 计 `tail_blocks`，**不计 `sil_blocks`**；否则计静音。
- 中途踩坑（第一版 FAIL，已修）：原把弱尾音块也喂给了噪声底学习，`floor` 被顶到 250 → `off=400` → 210 的弱尾音立刻变「静音」，保护失效（实测 0.520s）。改法：噪声底只在**非拖音**块上学。

## 四、没做的

- 没有真机麦克风录音实测：H1–H6 是 `VadGate` 单元级合成序列（rms/low_pct 直接喂），真实人声尾音分布（收尾辅音 s/sh 的 low_pct 常在 1–2%，可能低于 OFF_LOW 3.0 而不受保护）未测 → 需一段真录音 dump 后用 HEAR_DEBUG 日志复核。
- 没有重编 exe：`hear.py` 是听写链的 Python 侧文件，本轮未动 `pet.cs`，云主机镜像要等下次 git 提交同步。
- 没做前补 padding（speech_pad）实测：尾音已覆盖，起音前置缓冲未单独量。
- 未接入 Java/Android 侧（手机端 DaoBridge 自己的 VAD 未改）。
