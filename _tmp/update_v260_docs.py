# -*- coding: utf-8 -*-
import json, os

F = r'F:\Daodao'


def app_text(path, text):
    raw = open(path, 'rb').read()
    bom = raw.startswith(b'\xef\xbb\xbf')
    s = raw.decode('utf-8-sig')
    if not s.endswith('\n'):
        s += '\n'
    s += text
    open(path, 'wb').write(('\ufeff' + s if bom else s).encode('utf-8'))
    print('appended', path, len(text))


qp = os.path.join(F, '自我状态', '问题库.json')
q = json.load(open(qp, encoding='utf-8'))
for x in q['问题']:
    if x.get('id') == 'Q-202':
        x['复现'] = '手工：停道 → 假 edge_tts 放 F:\\Daodao\\_tmp\\v260_tts_test\\fake_mod\\edge_tts.py，state.txt 写 fail_once:0 → 设 PYTHONPATH 指向 fake_mod 启动 道.exe → curl /say?t=长句（>12字无标点）→ state=fail_once:2、sayd.py 含 DLG|RETRY、语音降级日志有「已自动重试 1 次成功」、/ping OK|道|260；state 写 always:0 再发一条 → 只增语音降级日志 DLG|ERR，崩溃日志不增，/ping 仍 OK。'
json.dump(q, open(qp, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('Q-202 repro fixed')

opt = '''

[已办][程序轮][2026-12-31 13:50] v2.60 程序优化与 APK 瘦身（Q-202 + Q-305，Q-022/Q-231 同根关闭）：①语音自动重试：pet.cs 写出的常驻合成脚本 sayd.py 对 edge-tts 偶发「No audio was received」自动隔 1 秒重试 1 次，成功回 DLG|RETRY|<id> 并写 语音降级日志.txt「已自动重试 1 次成功」；两次都失败仍回 DLG|ERR，上层只记降级不写崩溃日志；TtsdStart 每次启动比对脚本内容自动覆盖旧临时文件，老机器也会换到带重试的新版。假 edge_tts 真跑：fail_once 首次抛错第二次写 5KB → state=fail_once:2、sayd.py 自动更新含 DLG|RETRY、日志有自动重试成功、/ping OK；always fail → state=always:3、只增降级日志 DLG|ERR|No audio was received、崩溃日志 8→8、进程存活。②APK 清残留：src\\_apk\\assets 移出 11 个未被 dao.html 引用的旧件（_chk/blk0.js 1.67MB、blk1.js、_t4.png、_v138_tmp.png、_walk6_1..8.png）到 _bak\\apk_junk_v259_20261231；重打 道.apk 65,107,324→63,115,892 B（-1,991,432 B，62.09→60.19 MiB），zip 内无下划线/_chk/_tmp/.bak 残留，assets/dao.html 与源逐字节一致 HTML_VER=260，apksigner v2/v3 通过。③升版发版：APP_VER/HTML_VER/manifest 同升 260；重编 道.exe 46,350,336 B、重打 道.apk 63,115,892 B；新短链 exe https://aka.doubaocdn.com/s/q3FiabOFAs（Range 46350336 B）、apk https://aka.doubaocdn.com/s/tt6zqmcZpt（Range 63115892 B）；三页同发 260 均 finished（引导 7725340985576787242 / 清单 7725340831226514384 / 落地 7725341073338289114），线上实抓 data-ver=260、新链、新字节一致；发版自检 RELEASE_SELFCHECK|checks=6|hard_fail=0|PASS（手机真用 247 记 Q-007）；check_features 27/27、PROGVER PASS、FRAME_SCHED 7/7 PASS；Q-202/Q-305 关闭，Q-022/Q-231 作为 v2.59 僵尸端口同根问题一并关闭。
下一轮：①手机真用仍 247（Q-007），需用户装一次 2.60 APK（已瘦到 60.2MB）；②A1 头身比 5 张越界（face_0/5/7/11/12，Q-180 类）仍在；③face_3 略偏 2D、face_1 白兔偏淡、face_13 轻微白边可作形象候选；④落地页 9 个 assets/*.gif 缺件告警待清；⑤Q-308 pet.cs 旧贴图表情资源加载残留可下轮清理。
'''
app_text(os.path.join(F, '待优化.txt'), opt)

rel = '''

[2026-12-31 13:50 发版] v260（2.60）：程序优化与瘦身——Q-202：常驻合成脚本 sayd.py 对 edge-tts 偶发「No audio was received」自动隔 1 秒重试 1 次，成功回 DLG|RETRY 并记 语音降级日志；两次失败仍只记降级不写崩溃日志；TtsdStart 启动比对内容自动刷新旧临时脚本。假 edge_tts 真跑 fail_once→state=2/日志「已自动重试 1 次成功」/ping OK；always fail→state=3/崩溃日志 8→8/进程存活。Q-305：APK assets 移出未引用残留 _chk/blk0.js、blk1.js、_t4.png、_v138_tmp.png、_walk6_1..8.png 共 11 个文件，包体 65,107,324→63,115,892 B（-1,991,432 B，62.09→60.19 MiB），zip 无残留、assets/dao.html HTML_VER=260 与源一致、验签通过。升版发版：APP_VER/HTML_VER/manifest 同升 260（vc260/vn2.60）；重编 道.exe 46,350,336 B、重打 道.apk 63,115,892 B；新短链 exe https://aka.doubaocdn.com/s/q3FiabOFAs（Range 46350336 B）、apk https://aka.doubaocdn.com/s/tt6zqmcZpt（Range 63115892 B）；三页同发 260 均 finished（引导 7725340985576787242 / 清单 7725340831226514384 / 落地 7725341073338289114）；线上实抓 data-ver=260、新链、data-bytes 一致；发版自检 RELEASE_SELFCHECK|checks=6|hard_fail=0|PASS（仅手机真用 247 记 Q-007）；check_features 27/27、PROGVER PASS、FRAME_SCHED 7/7 PASS；Q-202/Q-305 关闭，Q-022/Q-231 同根关闭。
'''
app_text(os.path.join(F, '发版记录.txt'), rel)

syn = '''

2026-12-31 13:50  发版 v260：TTS 无音频自动重试 1 次（假 edge_tts 真跑通过）+ 守护脚本启动自动刷新；APK 清 11 个未引用旧残留 65,107,324→63,115,892 B（-1.9MB，60.19MiB）；exe 46,350,336 B；三页 finished data-ver=260；发版自检 hard_fail=0 PASS（手机真用 247 记 Q-007）。
'''
app_text(os.path.join(F, '同步日志.txt'), syn)

jpath = os.path.join(F, '自我状态', '网页更新记录.json')
arr = json.load(open(jpath, encoding='utf-8'))
arr.append({
    '时间': '2026-12-31 13:50', '版本': '260', '结论': 'PASS', '扣分': 0,
    '三页': ['app_17hnj8acgs2', 'app_17hpue26uuw', 'app_17jdxkgf27q'],
    'release': ['7725340985576787242', '7725340831226514384', '7725341073338289114'],
    '说明': 'v2.60 程序优化与瘦身：Q-202 常驻语音合成器对 edge-tts 偶发 No audio was received 自动隔 1 秒重试 1 次（DLG|RETRY，记语音降级日志；两次失败只记降级不写崩溃日志），sayd.py 启动比对自动刷新旧临时脚本；假 edge_tts 真跑 fail_once=2 成功、always fail 崩溃日志不增；Q-305 APK 清掉 _chk/blk0.js、blk1.js、_t4.png、_v138_tmp.png、_walk6_1..8.png 共 11 个未引用残留，包体 65,107,324→63,115,892 B（-1.9MB）；exe https://aka.doubaocdn.com/s/q3FiabOFAs（46,350,336 B）、apk https://aka.doubaocdn.com/s/tt6zqmcZpt（63,115,892 B）；线上三页实抓 data-ver=260、新短链与新字节一致；发版自检 6/6 hard_fail=0 PASS'
})
json.dump(arr, open(jpath, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('web record appended', len(arr))

cap = '''

### 十一、13:50 程序轮（v2.60 语音无音频自动重试 + APK 清 1.9MB 旧残留 + 三页发版）

- 真因：Q-202 edge-tts 偶发 `No audio was received`，常驻合成脚本 sayd.py 一次失败就直接回 `DLG|ERR`，上层回退 SAPI/外部脚本，语音会掉档；且 TtsdStart 只在 sayd.py 不存在时才写文件，旧机器上的老临时脚本永远不会更新。Q-305 APK assets 混入 11 个未被 dao.html 引用的旧件：`_chk/blk0.js`（1.67MB）、`_chk/blk1.js`、`_t4.png`、`_v138_tmp.png`、`_walk6_1..8.png`。
- 改动：pet.cs 的 `TtsdStart` 把 sayd.py 内容抽成 `daemonCode`，每次启动比对（统一换行、去尾部空白）不一致就覆盖；daemon 的 `run(l)` 循环 2 次，首次异常含 `no audio was received` 时删半成品输出、`time.sleep(1.0)` 后重试，成功返回 `DLG|RETRY|<id>`，两次都失败才抛给外层 `DLG|ERR`；`TtsdSynth` 识别 `DLG|RETRY|<id>` 并写 `语音降级日志.txt`「No audio was received，已自动重试 1 次成功」，校验输出 >2048B。APK 侧把 11 个残留移到 `_bak\\apk_junk_v259_20261231`（dao.html 引用检查全 False）。
- 真跑：BUILD_OK size=46350336 proc=1 res=296；假 edge_tts 模块（`_tmp\\v260_tts_test\\fake_mod\\edge_tts.py`）经 PYTHONPATH 注入：① `fail_once:0` → `/say` 长句后 state=`fail_once:2`（调 2 次）、旧 sayd.py 自动更新含 `DLG|RETRY`、降级日志新增 `[2026-12-31 13:46:05] ttsd : No audio was received，已自动重试 1 次成功`、`/ping OK|道|260`；② `always:0` → state=`always:3`（daemon 2 次 + 回退脚本 1 次）、降级日志新增 `DLG|ERR|No audio was received...`、崩溃日志行数 8→8、进程存活 `/ping OK|道|260`。恢复真实环境重启后 `/ping OK|道|260`，sayd.py 保留新版重试逻辑；`FRAME_SCHED|n=7|pass=7|fail=0|PASS`、`check_features` 27/27、`PROGVER|n=50|缺头或错版=0|未升版=0|PASS`。
- 发版：APP_VER/HTML_VER/AndroidManifest 同升 260（vc260/vn2.60）；重编 道.exe 46,350,336 B、全量重打 道.apk 63,115,892 B（65,107,324→63,115,892，-1,991,432 B，APK_MB 62.09→60.19，验签 v2/v3 true，包内 assets/dao.html 1,842,101 B HTML_VER=260 与源及随身版逐字节一致，zip 内 `/ _`/`_chk`/`_tmp`/`.bak` 残留 0）；新短链 exe https://aka.doubaocdn.com/s/q3FiabOFAs（Range 0-1/46350336，头 MZ）、apk https://aka.doubaocdn.com/s/tt6zqmcZpt（Range 0-1/63115892，头 PK）；三页同发 260 均 finished（引导 7725340985576787242 / 清单 7725340831226514384 / 落地 7725341073338289114），线上实抓三页 data-ver=260、data-exe/data-apk 新链、data-bytes 46350336/63115892 一致；发版自检 `RELEASE_SELFCHECK|checks=6|hard_fail=0|PASS`（手机真用 247 记 Q-007）；Q-202/Q-305 关闭，Q-022/Q-231 作为 v2.59 僵尸端口同根问题一并关闭。
'''
app_text(os.path.join(F, '能力检查', '2026-12-31.md'), cap)
