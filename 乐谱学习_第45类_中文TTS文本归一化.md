# 道 · 第45类学习：中文 TTS 文本归一化（TN）

日期：2026-12-25 18:24
类别：第45类（语音·中文 TTS 前处理）
主题：朗读前把阿拉伯数字、日期时间、温度、分数、百分比、范围、单位与加号改写为中文读法；英文缩写保真，链接/邮箱暂存不读错

## 来源（4 个）
1. Microsoft Learn — SSML 发音与 say-as 元素（date/time/telephone/characters 等）：https://learn.microsoft.com/zh-cn/azure/ai-services/speech-service/speech-synthesis-markup-pronunciation
2. Google Cloud Text-to-Speech — SSML 中文发音与 say-as 支持：https://docs.cloud.google.cn/text-to-speech/docs/ssml?hl=zh-cn
3. W3C — Speech Synthesis Markup Language (SSML) 1.1：https://w3c.github.io/speech-synthesis11/
4. 阿里云 — SSML 标记语言说明（say-as 中文日期/数字/金额）：https://help.aliyun.com/zh/ims/developer-reference/ssml-markup-language-description

## 可验证结论
1. 中文 TTS 不保证把裸阿拉伯数字读对（「6.9」易读成「六点九」或「六九」，「2026-12-25」可能逐位读），必须在送入引擎前做文本归一化（TN），与 SSML `say-as` 的 date/time/number 目标一致。
2. 年份要逐位读（二零二六），日期/月份/日、小数、整数按数值读；`18:05` 的分钟前导零必须保留「零」（十八点零五分），不能读成「十八点五分」。
3. 百分比按「百分之 + 数值」、温度按「零下 + 数值 + 摄氏度」、分数按「分母分之分子」、范围按「A到B」、单位按中文量词（km→公里）改写，才能避免口播歧义。
4. 英文缩写（PDF/APP/WiFi/A版）须原样保留，不能被数字规则误改；URL 与邮箱先占位保护，最后回填。
5. 归一化必须保持原句标点与句序不变，便于 `split_sentences()` 仍按标点分句、首句先响。

## 判据表
| 编号 | 判据 | 阈值 | 检查对象 |
|---|---|---|---|
| T1 | 年份/日期：2026 与 2026-12-25 转为中文数字 | 2026→二零二六；2026-12-25→二零二六年十二月二十五日 | normalize_for_tts |
| T2 | 小数/百分数：9.9元、85% | 九点九元；百分之八十五 | normalize_for_tts |
| T3 | 温度/负数：-5℃、2.5℃ | 零下五摄氏度；二点五摄氏度 | normalize_for_tts |
| T4 | 分数/范围：3/4、170-200秒 | 四分之三；一百七十到二百秒 | normalize_for_tts |
| T5 | 加号/单位/整数：3+证书、2.5km、120题46页 | 三加证书；二点五公里；一百二十题四十六页 | normalize_for_tts |
| T6 | 保真与兜底：PDF/APP/A版/WiFi 保持原样、混合句完整、空串不报错 | keep 集合 4/4 原样、无异常 | normalize_for_tts |

脚本：`F:\Daodao\tools\语音\tts文本归一判据.py` v1.0（支持 `--voice <path>` 与 `--corpus`，末行 `TTSTN|checks=6|pass=N|fail=N|PASS/FAIL`）

## 真跑输出（2026-12-25）
- 改代码前基线：`TTSTN|checks=6|pass=0|fail=6|FAIL`（T1–T6 全失败）
- 给 `voice.py` 打补丁后：`TTSTN|checks=6|pass=6|fail=0|PASS`（T1–T6 全过）
- `src\桌面分身\voice.py` 同步后：`TTSTN|checks=6|pass=6|fail=0|PASS`，两份 `ast.parse` 均 `AST_OK_BOTH`
- 语料真跑：`CORPUS 我说的话.txt changed=25/129`、`CORPUS 知识库.txt changed=40/173`；示例 `2026-11-06 21:15 唱儿歌 → 二零二六年十一月六日 二十一点十五分 唱儿歌`、`按 Win+V 能翻出最近复制的 25 条内容 → ...二十五 条...`
- 运行时真实调用：`voice.py say '6.9元的PDF有85%好评，3+证书班跑2.5km，气温-5℃，2026-12-25 18:05。'` → `SAY_RC=0`
- 代码改动：`F:\Daodao\voice.py` 与 `F:\Daodao\src\桌面分身\voice.py` 新增 `_CN_DIGITS/_cn_section/_int_to_cn/_num_to_cn/normalize_for_tts`，并把 `speak()` 的 `split_sentences(text)` 改为 `split_sentences(normalize_for_tts(text))`；备份 `voice.py.bak_20261225`、`src\桌面分身\voice.py.bak_20261225`

## 没做的
1. 未做真人听音对照，只验证了归一化文本与 TTS 调用成功；「二零二六」「六点九」在具体音色里的实际发音未逐条试听。
2. 语料扫描把行首时间戳前缀也计入了 changed（`我说的话.txt`/`知识库.txt` 实际朗读时是否包含该前缀未确认）；下一步在调用侧拆分「时间戳」与「正文」后重扫，避免把仅展示用的时间戳算成改动。
3. 未把该判据接入 `tools\daily_sync.ps1` 或 `tools\语音\语音体检.py` 自动流水线，目前是独立脚本手动真跑；下一步在 `语音体检.py` 末尾追加 `tts文本归一判据.py` 的调用并统一输出。
4. 未改 `pet.cs`、未重编 exe/apk、未升 versionCode；本轮只改运行时 `voice.py` 与源码副本。