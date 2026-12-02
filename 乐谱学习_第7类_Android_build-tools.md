# 第7类首轮学习：Android build-tools 打包链（aapt2 / zipalign / apksigner）

学习时间：2026-12-02 20:25　｜　判据：`tools\apk\打包判据.py`　｜　真跑：`APKPACK|n=6|pass=6|fail=0|PASS`

## 为什么要现在学

这一轮 v1.77 发版，我又是照 `src\_apk\build.ps1` 的老顺序（aapt2 → javac → d8 → add_dex → zipalign → apksigner）跑下来的。
顺序对不对、为什么不能反过来、包里到底该干净到什么程度，之前一直是「照着跑没出事」，没真读过一手文档。
这次一边发版一边把三份资料读了，把结论落成六条能跑的判据。

## 三份一手资料

1. **apksigner 官方工具页**（developer.android.google.cn/tools/apksigner）
   明确写了：v1/v2/v3 是否启用由 `--min-sdk-version` / `--max-sdk-version` 的值决定，不是无条件全开；
   并且「若你用 zipalign 对齐 APK，要在签名**之前**做」。这句话就是顺序的正解。
   https://developer.android.google.cn/tools/apksigner?hl=en

2. **apksig 的 ApkSigner.java**（android.googlesource.com/platform/tools/apksig）
   `setAlignmentPreserved` 默认 false，签名器会按 `LIBRARY_PAGE_ALIGNMENT_BYTES` 页对齐 native 库、
   其余未压缩文件按 **4 字节** 对齐并重排偏移。也就是说签名会动偏移，签完再 zipalign 必然破坏 v2/v3 签名。
   https://android.googlesource.com/platform/tools/apksig/+/master/src/main/java/com/android/apksig/ApkSigner.java

3. **apksigner sign 的用法文本**（同一仓库 help_sign.txt）
   逐条列出 `--v1/--v2/--v3-signing-enabled`，并注明 v3 不支持多签名者。
   https://android.googlesource.com/platform/tools/apksig/+/master/src/apksigner/java/com/android/apksigner/help_sign.txt

## 落成的判据（六条，全部在 `道.apk` 上真跑）

| 编号 | 判的什么 | 口径 | 依据 | 本版结果 |
|---|---|---|---|---|
| P1 | 版本号自洽 | `versionCode` 与 `versionName` 末段同值 | badging 输出 | PASS vc=177 vn=1.77 |
| P2 | 无备份残留 | 包内不得有 `.bak/.old/_new\d*` | 历史上真打进去过 `.bak` | PASS 0 |
| P3 | 跨族重复图 | 同 md5 的 png 若分属不同前缀族＝误拷 | `_walk6_2/_walk6_4` 同帧属正常，不报 | PASS 0 组 |
| P4 | 对齐 | `zipalign -c -p 4` 返回 0 | ApkSigner 默认 4 字节对齐 | PASS |
| P5 | 签名 | v2 与 v3 都为 true | 官方页：由 min/max SDK 决定 | PASS |
| P6 | 包内页面版本 | `assets/dao.html` 的 HTML_VER == versionCode | 手机端读它显示版本 | PASS 177/177 |

真跑原文：

```
  P1 版本号一致               PASS  vc=177 vn=1.77
  P2 无备份残留               PASS  命中 0：[]
  P3 跨族重复图               PASS  重复 0 组：[]
  P6 包内页面版本              PASS  HTML_VER=177 vs vc=177
  P4 zipalign 4 字节对齐     PASS  rc=0
  P5 签名 v2/v3            PASS  v2=True v3=True
APKPACK|n=6|pass=6|fail=0|PASS
```

## 这轮踩到的两个坑（记下来）

- P3 一开始按「同内容即重复」判，`_walk6_2` 与 `_walk6_4` 这种走路循环同帧直接把它判 FAIL。
  走路八帧里本来就会有两帧姿态完全重合，判据得认「同族重复正常、跨族重复才是误拷」。
- 改族名时先 `os.path.basename` 再正则，后缀 `.png` 挡住了 `[0-9_]+$`，导致同族被判成异族。
  必须 `os.path.splitext` 先剥后缀。

## 没做的（如实列）

1. 没有自己做 `aapt2 link --split`，多 ABI / 多语言拆包没试过（当前只有一个 dex 和一批 assets，用不上）。
2. 没验 v4 签名与 `.idsig`（手机侧走普通安装，用不到增量安装）。
3. 没量 zipalign 前后的加载差异（需要真机冷启计时，等手机装 1.77 再说）。
4. 体积归因只做了重复图与备份残留两项，没有按 assets 前缀统计占比（那条留给下一轮）。
5. 第5类二轮（Silero ONNX + WER/RTF）仍未做，排在它后面。
