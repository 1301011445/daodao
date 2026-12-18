# 第35类三轮：SAPI 短句走同一口型包络（2026-12-18）

## 来源
- Meta Oculus Lipsync Guide（audio → viseme，静音嘴闭合）  
  https://developers.meta.com/horizon/documentation/unreal/audio-ovrlipsync/
- Rhubarb Lip Sync 文档（第一帧 0.00s，结束帧闭合 X）  
  https://www.npmjs.com/package/rhubarb-lip-sync

## 判据表
| 编号 | 判据 | 本轮结果 |
|---|---|---|
| E1 | play_audio.py 输出 24fps/5帧平滑/-45dB ENV | PASS |
| E2 | pet.cs 解析 ENV| 写入 speakEnv | PASS |
| E3 | 渲染取 speakEnv；且 SAPI 走 EnvFromWavBytes+SetOutputToWaveStream+SoundPlayer | PASS |
| E4 | 合成信号 48 帧、峰值≥80、首段0、末帧0、maxjump≤70 | PASS（maxjump=60） |
| E5 | 真实 TTS 样本包络：峰值≥80、静音≥5%、末帧0 | PASS（123帧，静音37%） |
| E6 | 全静音全0；重复调用逐帧一致 | PASS |

## 改动
上一轮只有播放器（edge/TTSd）路径吐 `ENV|`；≤12 字短句走 SAPI 直出扬声器，仍是固定正弦口型。本轮把 SAPI 短句也接到同一套 24fps RMS 包络：

1. `SapiSay` 改为 `SetOutputToWaveStream(ms)` 先把短句合成进内存 WAV；
2. 新增 `EnvFromWavBytes(byte[])`：解析 RIFF/fmt/data，按 24fps 分帧算 RMS，5 帧滑动平均，峰值归一化 0–100，低于 −45 dB 归 0，末帧归 0（与 Python `build_envelope` 同口径）；
3. 把包络写入 `speakEnv`，用 `SoundPlayer` 播内存 WAV，嘴的开合继续由渲染端 `speakEnv[eIdx]/100f` 驱动，失败则回退默认输出/原路径。

## 判据复跑
`python -X utf8 F:\Daodao\tools\语音\口型包络判据.py`（E3 已扩到检查 SAPI wav 包络 + SoundPlayer）：
```
LIPSYNC_ENV_DETAIL|E1=PASS|E2=PASS|E3=PASS|E4=PASS|E5=PASS|E6=PASS
LIPSYNC_ENV|n=6|pass=6|fail=0|PASS
```
重编译：`BUILD_OK size=46435328 proc=1 res=296`；`/say` 短句触发后 3 秒 `/ping` 正常、进程数 1。
备份：`_bak\pet_20261218_sapi前.cs.bak`。

## 没做的
- 手机端 `dao.html` / 原生 `DaoNative.speakEdge` 仍没有口型层（Q-099 保持打开）。
- 未在真人耳听条件下核对 SAPI 改走 SoundPlayer 后的音色/延迟（只确认进程存活与接口正常）。