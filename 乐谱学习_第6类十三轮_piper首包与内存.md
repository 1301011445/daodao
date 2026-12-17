# 乐谱学习 · 第 6 类十三轮 · piper-tts 实装测首包、RTF 与内存

- 日期：2026-12-17 晚（更新轮）
- 类别：第 6 类 piper / Coqui TTS（排班第 6 行，今天标已学）
- 上一轮（十二轮）只做了资料调研，这一轮把 piper-tts 真装上、真下模型、真出声、真计时。

## 一、来源（可复核）

1. piper-tts 1.8.0 已装在本机 `E:\Python313\Lib\site-packages\piper`，接口实测：`PiperVoice.load(model_path, config_path=None, use_cuda=False, espeak_data_dir=...)`；`PiperVoice.synthesize(text, syn_config=None, include_alignments=False) -> Iterable[AudioChunk]`（`AudioChunk` 带 `audio_int16_array` / `audio_int16_bytes` / `sample_rate`）。仓库：https://github.com/OHF-Voice/piper1-gpl
2. 中文模型：`zh_CN-huayan-medium`（espeak voice=cmn，sample_rate=22050，quality=medium），取自 https://huggingface.co/rhasspy/piper-voices/tree/main/zh/zh_CN/huayan/medium （本机经 hf-mirror 下载：`.onnx` 63,201,294 B + `.onnx.json` 4,822 B，落在 `F:\Daodao\models\piper\`）。
3. 同族对照：Coqui XTTS-v2（https://github.com/coqui-ai/TTS ）——6 秒克隆、16 语，但要 torch，CPU 上比 piper 更重，维持上一轮结论：不实装。

（模型路径的坑：piper-voices 仓库按「语言族/区域/说话人/档位」分层，中文在 `zh/zh_CN/huayan/medium/`，不是 `zh_CN/huayan/medium/`；第一次按后者下回来的是 15 字节的 "Entry not found"。）

## 二、判据表（脚本 `F:\Daodao\tools\语音\piper首包判据.py`，实测值来自本机 2026-12-17 20:2x 连续两次运行）

| 编号 | 判据 | 阈值 | 实测 | 结果 |
|---|---|---|---|---|
| P1 | 模型加载耗时 | ≤ 3000 ms | 3786–4406 ms | FAIL |
| P2 | 首块延迟（冷→热） | ≤ 1800 ms | 冷 2270–8225 ms，热 1519–1559 ms | PASS |
| P3 | 稳态单句 RTF（热） | ≤ 0.30 | 0.369（冷 0.55–1.95）；4.1 秒音频要 1.52 秒合成 | FAIL |
| P4 | 常驻内存增量 | ≤ 350 MB | +85 MB（51→136 MB） | PASS |
| P5 | 输出有效音频 | 峰值 ≥ 500 | 峰值 32767，186 KB，22050 Hz | PASS |
| P6 | 路由判定 | 首块 ≤150 ms 才可替代主链路，否则只做降级 | 首块 1519 ms → **只做离线降级** | PASS |

原始输出（末行）：`PIPER|n=6|pass=4|fail=2|FAIL`（明细写 `tools\语音\piper首包判据.json`）。

## 三、结论（能验证的三句）

1. piper 中文 medium 在本机稳态首块 1.52 秒、RTF 0.37，达不到「短句主引擎」的 150 ms 首字线（现网电脑 TTS 冷测 240 ms / 热 12 ms），**不替换主链路**，只登记为离线/断网降级候选。
2. 内存代价小（+85 MB），音频有效，模型 63 MB——如果以后要做「断网也能开口」，piper 可用，但必须配预热常驻（加载要 3.8 秒）。
3. x_low 档（`zh_CN-huayan-x_low`）没测，是唯一可能把 RTF 压到 0.3 以下的现成选项。

## 四、没做的

- 没测 `x_low` 档与多线程（num_threads）对 RTF 的影响。
- 没接进 pet.cs / dao.html：判据 P1、P3 没过，只做降级不进主链路，所以本轮不改两端代码、不升版。
- 没测英文模型，没做与 edge-tts 的 A/B 听感。