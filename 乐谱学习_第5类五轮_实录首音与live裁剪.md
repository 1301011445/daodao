# 第5类五轮 · Whisper / sherpa-onnx / Vosk：真实波形回放复核首音 + live 喂流改从裁剪点起

日期：2026-12-16　轮次：第 5 类五轮（四轮落了 VAD_PAD=160ms 与 trim_to_onset，但只用合成序列验过；本轮拿真实 TTS 录音回放，并补掉「live 识别流仍从 t=0 喂」的口子）
脚本：`F:\Daodao\tools\语音\首音实录判据.py`（V1–V7，7 项）

## 一、来源（≥3）

1. **Silero VAD utils_vad.py（一手源码）** — `VADIterator` 的 pre-roll：开头垫一段静音/底噪再由 VAD 判，`speech_pad_ms` 回退命中首音素；实时喂流同样按「检测到语音后从回退点起送识别器」，不是从流开头送。
   https://raw.githubusercontent.com/snakers4/silero-vad/master/src/silero_vad/utils_vad.py
2. **Switchboard Audio SDK · SileroVAD Extension** — VAD 需多帧（≥min_speech）才激活，确认前约 100–200ms 语音已发生；实测 `speechPadMs` 100–200ms 才捡得回丢掉的音素；确认延迟 = min_speech，因此缓冲必须 ≥ pad + min_speech。
   https://docs.switchboard.audio/extensions/silero-vad/
3. **sherpa-onnx silero-vad 文档（k2-fsa）** — 16k 帧长 512 样本（32ms），min_speech_duration 默认 0.25s，与 pre-roll 配合。
   https://k2-fsa.github.io/sherpa/onnx/vad/silero-vad.html
4. **Vosk API 文档（alphacep）** — 流式识别 `AcceptWaveform` 按送入顺序解码，前导静音/无关片段送入不影响结果但会拉长首字延迟，且与 wav 不一致时 live 先出的半截结果难回退。
   https://alphacephei.com/vosk/install

一句话：**VAD 确认说话时已经是起音后 ~0.25s；只裁 wav 还不够——边录边喂识别器那条路也必须先缓住、确认后从 onset_t 对应块起喂，且缓冲要盖住 pad+min_speech。**

## 二、判据表（真实 wav 回放：%TEMP%\daovoice\2063464028.wav，24k→16k，取前 4s，前后拼高通底噪）

| 编号 | 判据 | 阈值 | 改动前 → 改动后 |
|---|---|---|---|
| V1 | 真波形触发说话 | spoke=True | spoke@1.95s PASS |
| V2 | onset_raw 与真实首音（能量+频带独立判，连续 2 块 rms≥450 且低带≥6%）差在 pad 覆盖内 | ≤pad+2块 | onset_raw 1.664 真首音 1.696（-1 块）PASS |
| V3 | onset_t = max(0, onset_raw − pad)，不晚于真实首音，回退 ≤ pad+2 块 | =160ms | onset_t 1.504 = 首音前 192ms PASS |
| V4 | trim_to_onset 裁后 === raw[s0:]，且 s0 与首音块差 ≤ pad 覆盖 | 样本相等 | s0=24064，首音块 27136，保留 192ms 含首音块 PASS |
| V5 | live 缓冲：pre_blocks 盖住 pad+min_speech+3；preroll_cut 选出首喂块 ≤ 真实首音块且 ≥ 裁剪点 | 首块=floor(onset_t/块)±1 | 旧：prebuf 8 块→首喂块 58，晚于首音块 52 **FAIL**；改 15 块后首喂块 47=期望 47 PASS |
| V6 | 前导底噪 +1s：onset_t 与真实首音同向位移 1.0s | ±2 块 | 1.504→2.496 位移 0.992s = 首音位移 PASS |
| V7 | 回归：首音前置判据 PAD 8/8 + 尾音保护 TAIL 7/7 | 全 PASS | PASS |

全量：`REAL|n=7|pass=7|fail=0|PASS`

## 三、落地与踩坑

- `hear.py` 新增模块级 `preroll_cut(buf_n, elapsed, onset_t, block)`：缓冲 buf_n 块、最右端时间 elapsed 时，从缓冲哪个下标起喂。
- `record_with_vad` 的 live 路：确认说话前每块只进 `prebuf` 不上队列；`gate.spoke` 一置真就 `preroll_cut` 选起点把 `prebuf[gi:]` 一次喂掉，之后每块直喂；收尾补喂的 `tail_from` 也改成从 onset 块起（旧代码 `fed` 恒 0 且 `feed_err is None` 是列表永假，顺带修正）。
- 踩坑 1：最初 `pre_blocks = pad/block + 3 = 8 块 (0.256s)`，但确认要等 min_speech（0.25s），elapsed−onset_t≈0.29s > 缓冲，`preroll_cut` 被钳到 0，首喂块 58 反而晚于首音块 52 —— V5 抓出；改成 `pad/块 + min_speech/块 + 3 = 15 块`。
- 踩坑 2：判据初版合成噪声长度 1.5s 不是 32ms 整块（46.875 块），波形相位错位让 V2/V6 误报；取整到整块后稳定。
- 踩坑 3：onset_raw 可能比「能量首音」晚几块（确认窗口里前几块被门槛滤掉），只要 `onset_t ≤ 真实首音 ≤ onset_t+pad` 就算捡回；V2 按覆盖判而非按等值判。
- `_bundle\hear.py` 已同步；随 v2.47 重编 exe 上线。

## 四、没做的

- 真麦克风实录（环境没法开口说话）：本轮用 TTS 缓存 wav 回放代替，待真机有人说话时看 `HEAR_DEBUG` 日志复核一次。
- `_feeder` 里「模型没读好先 sleep 0.02 再取」只轮询一次，若模型 40ms 后才就绪会丢最早几块（走尾部补喂兜底）；下一轮第 5 类六轮可改 `ready.wait()`。
- 手机端 DaoBridge 录音链路未同步 preroll（下一轮第 6 类十一轮）。
