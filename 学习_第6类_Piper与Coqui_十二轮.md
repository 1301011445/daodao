# 其它技能学习：第6类（语音合成引擎）Piper 与 Coqui XTTS

日期：2026-12-17 ｜ 对应学习排班第 6 项（piper/Coqui 待学 → 已了解）

## 来源
- Coqui XTTS-v2 模型卡：6 秒参考音频零样本克隆、16 语含中文、24kHz https://huggingface.co/coqui/XTTS-v2 （镜像摘要 http://www.shturl.cc/cf25bdf494e3ddbf640ffe3a536ea299）
- arXiv 2406.04904《XTTS: a Massively Multilingual Zero-Shot TTS Model》：VQ-VAE + 扩散解码 + 说话人条件 https://arxiv.org/pdf/2406.04904v1
- Picovoice 2026 本地 TTS 横评：Piper=VITS 导出 ONNX，30+ 语 100+ 声，CPU 上约 0.35× 实时、峰值内存 2.6 GB、首包 ~1720ms、GPLv3/MIT https://picovoice.ai/blog/on-device-tts/
- Pi DIY Lab 指南：Coqui TTS 公司 2024 年已关停，社区 fork 维护（pip install coqui-tts，需 torch）；Piper 是树莓派级离线推荐 https://pidiylab.com/text-to-speech-raspberry-pi-piper/

## 结论（对「道」的启发）
1. Piper：轻、离线、CPU 可跑，适合「道」本地兜底声；但首包延迟 ~1.7s，不适合我们 150ms 级 /tts 目标，只做降级用。
2. Coqui XTTS-v2：6 秒克隆、24kHz、支持中文——可给「道」做「多音色/近情感」路线；但依赖 torch，CPU 推理慢，需先预热或离线预生成。
3. Coqui 官方 2024 已停，若要试走社区 `coqui-tts`；license CPML 商用有限制，商用前需核对。

## 判据表
| 项 | 内容 | 结果 |
|---|---|---|
| P1 | 记录 Piper/Coqui 的安装命令与许可证 | 文档有（coqui-tts / CPML；Piper GPLv3 或 MIT 双版本） |
| P2 | 说明为何暂不接进 /tts 主链路 | 延迟/体积/依赖不合 150ms 目标 |
| P3 | 给出后续验证步骤 | 见下 |
（本轮为调研，未改代码，不出硬判据）

## 后续验证步骤（待做）
- `E:\Python313\pip install piper-tts` 试装 + 下 zh_CN 音色，测首包与 rtm 实时比。
- 对比项：首包延迟(ms)、内存、音质主观、许可证。

## 没做的
- 没装、没跑、没接入 pet.cs/dao.html。
