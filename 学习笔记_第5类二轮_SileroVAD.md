# 学习笔记 · 第5类二轮：Silero VAD(ONNX) 与 RTF/WER 口径

时间：2026-12-02 20:50　对象：道 的语音收尾判定

## 一手材料
1. 模型本体 `silero_vad.onnx`（snakers4/silero-vad v5 结构，2,204,103 B）——直接读输入输出签名：
   `input[1,512] float32`、`state[2,1,128]`、`sr int64`；输出 `output[1,1]` 概率、`stateN[2,1,128]`。
2. 官方仓库 https://github.com/snakers4/silero-vad （README 抓取被安全策略挡，改以模型自证 + 实测校准）
3. PyPI silero-vad 包描述页（用于核对 16k/512 窗的官方口径）

## 学到的三条硬口径
- **窗 512 样本 / 16k = 32ms，跳步等于窗长（不重叠）**；换成 1024 会让短促语音整段漏检。
- **必须喂 64 样本的上一段尾部作上下文**：v5 结构是 `[64 ctx][512 cur]`。我第一版直接喂 512，同一段 4.43s 语音最大概率只有 **0.029**，分段 0 段——不是模型坏，是缺上下文。
- **迟滞对偶**：起判 0.5、收判 0.35，加"连续 4 帧才起/连续 9 帧才收"（≈128ms/288ms）防抖。

## 判据（tools\语音\识别性能判据.py，真跑 7/7 PASS）
| 编号 | 判据 | 实测 |
| --- | --- | --- |
| W1 | 模型可加载、输入 2 维 | 2,204,103 B，in=[None,None] |
| W2 | 静音概率低 | 40 帧静音 p=0.011 |
| W3 | 语音概率高 | max p=1.000（138 帧） |
| W4 | 窗/跳步口径 | win=512 hop=512 16k |
| W5 | RTF ≤ 0.05 | rtf=0.0081（0.036s / 4.43s） |
| W6 | 分段合理 | 3 段、语音占比 0.79 |
| W7 | 迟滞阈值对偶 | on=0.50 / off=0.35 |

## 踩过的坑
- 缺 64 样本上下文 → 概率塌到 0.02–0.03，判据 W3/W6 双 FAIL（这条是"看起来模型失效"的真凶）。
- `importlib.util` 必须先 `import importlib.util`，直接 `import importlib` 取 `util` 会 AttributeError。

## 还没做的
- 把 Silero 接进 pet.cs / dao.html 替换能量 VAD（当前 exe/apk 仍是能量口径）。
- WER 口径没接：需要参考文本 + 识别结果对齐，本轮只做 RTF 与分段。
- 端上不能直接跑 ONNX（Android 需 onnxruntime-android 或转 ncnn/TFLite）。
