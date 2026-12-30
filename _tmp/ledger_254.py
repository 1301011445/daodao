# -*- coding: utf-8 -*-
import json, io, time, shutil, os
p = r'F:\Daodao\自我状态\版本账本.json'
d = json.load(io.open(p, encoding='utf-8'))
now = time.strftime('%Y-%m-%d %H:%M')
shutil.copy2(p, p + '.bak_20261230_v254')
d['真用']['电脑'] = {'最后': now, '版本': '254', '证据': '进程 道.exe /ping OK|道|254'}
hist = d.get('历史', [])
if not any(h.get('版本') == '2.54' for h in hist):
    hist.insert(0, {
        '版本': '2.54',
        '时间': now,
        '内容': 'sp12 白衫少年：手机内嵌立绘换 v71 高清抠图重制的 280x420（去脚底白块/腿间白条/肩头白角）；手机 WPN_AX/AY[12] 0.6893/0.5509→0.6464/0.5405、电脑 0.6893/0.5509→0.6643/0.4844（按立绘右手掌心重标）；build.ps1 全量重打 APK 修正此前包里仍写 2.52 的 AndroidManifest，并补齐 12-18 后未进包的走路/表情素材（apk 62,213,436→65,131,900 B）；APP_VER/HTML_VER/manifest 同升 254',
        'exe字节': 46369792,
        'apk字节': 65131900,
        '两页': 'data-ver=254（清单 7725111022915439904 / 引导 7725111125986970932 / 落地 7725111143576521679 均 finished）',
        '直链': {'exe': 'https://aka.doubaocdn.com/s/JHBumbh9kY', 'apk': 'https://aka.doubaocdn.com/s/PUd86Tcb9X'},
    })
d['历史'] = hist
io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
print('ledger updated', now)
