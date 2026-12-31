# -*- coding: utf-8 -*-
"""2026-12-31 v254 收尾：账本（版本账本/网页更新记录）、发版记录、同步日志 统一补记。"""
import io, json, shutil, time

NOW = time.strftime('%Y-%m-%d %H:%M')
NEW_EXE = 'https://aka.doubaocdn.com/s/gzWbDbijWH'
OLD_EXE = 'https://aka.doubaocdn.com/s/JHBumbh9kY'
APK = 'https://aka.doubaocdn.com/s/PUd86Tcb9X'
REL = ['7725254345278016474', '7725254426130664405', '7725254289601645540']

# 1) 版本账本
p = r'F:\Daodao\自我状态\版本账本.json'
d = json.load(io.open(p, encoding='utf-8'))
shutil.copy2(p, p + '.bak_20261231_v254b')
h = d['历史'][0]
assert h['版本'] == '2.54', h['版本']
h['内容'] = (h['内容'].replace('电脑 0.6893/0.5509→0.6643/0.4844', '电脑 0.6893/0.5509→0.6614/0.5281')
             + '；12-31 重传 23:01 重编的电脑端锚点修正版 exe（0.6614/0.5281）并三页重发 finished，旧锚点链 JHBumbh9kY 下线')
h['直链']['exe'] = NEW_EXE
h['两页'] = ('data-ver=254（12-30 首发 清单 7725111022915439904 / 引导 7725111125986970932 / 落地 7725111143576521679；'
             '12-31 换 exe 链重发 引导 %s / 清单 %s / 落地 %s 均 finished）' % (REL[0], REL[1], REL[2]))
io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
print('版本账本 ok')

# 2) 网页更新记录
p2 = r'F:\Daodao\自我状态\网页更新记录.json'
w = json.load(io.open(p2, encoding='utf-8'))
shutil.copy2(p2, p2 + '.bak_20261231_v254b')
w.append({'时间': NOW, '版本': '254', '结论': 'PASS', '扣分': 0,
          '三页': ['app_17hnj8acgs2', 'app_17hpue26uuw', 'app_17jdxkgf27q'], 'release': REL,
          '说明': 'exe 直链 %s→%s（46369792 B）；线上抽查三页 data-ver=254、data-exe 新链一致' % (OLD_EXE, NEW_EXE)})
io.open(p2, 'w', encoding='utf-8').write(json.dumps(w, ensure_ascii=False, indent=1))
print('网页更新记录 ok')

# 3) 发版记录
p3 = r'F:\Daodao\发版记录.txt'
entry = (
    '\n[2026-12-30 23:10 发版] v254（2.54）：sp12 白衫少年立绘换 v71 高清抠图重制 280x420 webp（去脚底大片白底/腿间白条/肩头白角）；'
    '手机 dao.html 内嵌 FACES[12] 换新图、WPN_AX/AY[12] 0.6893/0.5509→0.6464/0.5405；桌面 pet.cs WPN_AX/AY[12] 0.6893/0.5509→0.6614/0.5281（按真实右手掌心重标），'
    'build.ps1 全量重打 APK 修正 AndroidManifest 仍写 2.52 并补齐 12-18 后未进包的走路/表情素材（apk 62,213,436→65,131,900 B）；APP_VER/HTML_VER/manifest 同升 254。'
    '三页首发 254 finished（清单 7725111022915439904、引导 7725111125986970932、落地 7725111143576521679），当时 exe 链仍为旧锚点版 JHBumbh9kY。\n'
    '[2026-12-31 %s 发版收尾] v254 补正：重传 12-30 23:01 重编的电脑端 exe（46,369,792 B，新锚点 0.6614/0.5281）得新短链 %s（Range 总字节 46369792）；'
    '三页源码 + 本地 vermanifest 副本 data-exe 换新链、2.54 说明补「电脑端安装包 12-31 已换为修正版」；重发三页 finished（引导 %s / 清单 %s / 落地 %s，落地页发布仍有 9 个 assets/*.gif 缺件告警同前）；'
    '线上抽查三页 data-ver=254、data-exe=%s、data-apk=%s、data-bytes=46369792/65131900。sp12白底手位判据 S4/S5 窗口径改窄后复测见待优化。\n'
) % (NOW[11:], NEW_EXE, REL[0], REL[1], REL[2], NEW_EXE, APK)
with io.open(p3, 'a', encoding='utf-8', newline='') as f:
    f.write(entry)
print('发版记录 ok')

# 4) 同步日志
p4 = r'F:\Daodao\同步日志.txt'
with io.open(p4, 'a', encoding='utf-8', newline='') as f:
    f.write('\n[%s] v254 收尾发版：重传 exe → %s（46369792 B），三页重发 finished（%s），线上 data-ver=254 一致\n' % (NOW, NEW_EXE, '/'.join(REL)))
print('同步日志 ok')
