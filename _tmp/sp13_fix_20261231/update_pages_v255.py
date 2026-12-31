# -*- coding: utf-8 -*-
"""2026-12-31 v255：三页发布源与本地 vermanifest 副本同升 255
  - data-ver 254->255，data-exe/data-apk 换新短链，data-bytes 换新字节
  - 引导页/落地页 文案 v2.54 -> v2.55、版本行 2.55 · 2026-12-31
  - 版本清单加 2.55 更新说明，当前版本号与字节同步
"""
import io, os, shutil

SRC_GUIDE = r'F:\Daodao\引导页_src\index.html'
SRC_MAN = r'F:\Daodao\版本清单_src\index.html'
LAND = r'C:\Users\LDY\Doubao\chats\2026-11-11\new-chat\道落地页\道_落地页_v069.html'
LOCAL_MAN = r'C:\Users\LDY\Doubao\chats\2026-11-11\new-chat\vermanifest\index.html'
OLD_EXE = 'https://aka.doubaocdn.com/s/gzWbDbijWH'
OLD_APK = 'https://aka.doubaocdn.com/s/PUd86Tcb9X'
NEW_EXE = 'https://aka.doubaocdn.com/s/vWX2VHdevr'
NEW_APK = 'https://aka.doubaocdn.com/s/5ISRcfVWc2'
OLD_B_EXE = '46369792'
OLD_B_APK = '65131900'
NEW_B_EXE = '46354944'
NEW_B_APK = '65144188'
BAK = r'F:\Daodao\_bak\v255_20261231'
os.makedirs(BAK, exist_ok=True)


def backup(p):
    dst = os.path.join(BAK, os.path.basename(p) + '.bak_20261231_v255')
    if not os.path.exists(dst):
        shutil.copy2(p, dst)


def rep(s, old, new, cnt=1):
    assert s.count(old) == cnt, (old[:60], s.count(old), cnt)
    return s.replace(old, new, cnt)


def patch_guide(path, is_landing=False):
    s = io.open(path, encoding='utf-8', newline='').read()
    backup(path)
    s = rep(s, 'data-ver="254"', 'data-ver="255"')
    s = rep(s, OLD_EXE, NEW_EXE)
    s = rep(s, OLD_APK, NEW_APK)
    s = rep(s, 'data-bytes="%s"' % OLD_B_EXE, 'data-bytes="%s"' % NEW_B_EXE)
    s = rep(s, 'data-bytes="%s"' % OLD_B_APK, 'data-bytes="%s"' % NEW_B_APK)
    s = rep(s, '道.exe · v2.54', '道.exe · v2.55')
    s = rep(s, '道.apk · v2.54', '道.apk · v2.55')
    s = rep(s, '版本 2.54 · 2026-12-30', '版本 2.55 · 2026-12-31')
    io.open(path, 'w', encoding='utf-8', newline='').write(s)
    print('patched', path, len(s))


def patch_manifest(path):
    s = io.open(path, encoding='utf-8', newline='').read()
    backup(path)
    s = rep(s, 'data-ver="254"', 'data-ver="255"')
    s = rep(s, OLD_EXE, NEW_EXE)
    s = rep(s, OLD_APK, NEW_APK)
    note = ('<p>本次更新：2.55——青衫少女（13号）立绘换清：手机里那张旧图的脚底大片白色地面阴影去掉了，'
            '换成和电脑端同一张干净立绘；长剑握点按真实右手掌心重标，剑柄贴住手心不再挂空（手机端、电脑端同步）；'
            '顺带把 12 号白衫少年、13 号青衫少女的名称标回正确；更新于 2026-12-31。</p>\n')
    anchor = '<p>本次更新：2.54——'
    assert s.count(anchor) == 1
    s = s.replace(anchor, note + anchor, 1)
    s = rep(s, '当前版本号：254（电脑 46369792 字节，手机 65131900 字节）',
            '当前版本号：255（电脑 46354944 字节，手机 65144188 字节）')
    io.open(path, 'w', encoding='utf-8', newline='').write(s)
    print('patched', path, len(s))


patch_guide(SRC_GUIDE)
patch_guide(LAND, True)
patch_manifest(SRC_MAN)
# 本地 vermanifest 副本同步
backup(LOCAL_MAN)
shutil.copy2(SRC_MAN, LOCAL_MAN)
print('synced', LOCAL_MAN)
