# -*- coding: utf-8 -*-
"""2026-12-30 v254：手机/桌面两端的 sp12 白衫少年
  ① 内嵌立绘 FACES[12] 换成由 v71 高清抠图重建的 280x420（去脚底白块/腿间白条/肩头白角）
  ② 武器手位锚点 WPN_AX/WPN_AY[12] 按实像素手位重标（手机 0.6464/0.5405，桌面 0.6643/0.4844）
  ③ 版本 253 -> 254
"""
import io, os, re, shutil, hashlib

BAK = r'F:\Daodao\_bak\sp12_v72_20261230'
os.makedirs(BAK, exist_ok=True)
DAO = r'F:\Daodao\src\_apk\assets\dao.html'
DAB = r'F:\Daodao\道-随身版.html'
PET = r'F:\Daodao\src\桌面分身\pet.cs'
MAN = r'F:\Daodao\src\_apk\AndroidManifest.xml'
NEWWEBP = r'F:\Daodao\_tmp\sp12_probe\FACES_12_new_q92.webp'

def backup(p):
    dst = os.path.join(BAK, os.path.basename(p) + '.bak_20261230_v254')
    if not os.path.exists(dst):
        shutil.copy2(p, dst)

# ---------- 1. dao.html ----------
s = io.open(DAO, encoding='utf-8', newline='').read()
backup(DAO)

# FACES[12]
i = s.find('var FACES = [')
j = s.find('[', i)
depth = 0; k = j; instr = False; q = ''
while k < len(s):
    c = s[k]
    if instr:
        if c == q: instr = False
        k += 1; continue
    if c in '"\'': instr = True; q = c
    elif c == '[': depth += 1
    elif c == ']':
        depth -= 1
        if depth == 0: break
    k += 1
seg = s[j:k + 1]
body = seg[1:-1]
items = re.findall(r'"[^"]*"', body)
assert len(items) == 14, len(items)
old_item = items[12]
assert old_item.startswith('"data:image/webp;base64,UklGRsgwAABXRUJQVlA4WAoA'), old_item[:60]
import base64
b64 = base64.b64encode(open(NEWWEBP, 'rb').read()).decode()
new_item = '"data:image/webp;base64,%s"' % b64
# 在 FACES 段内做一次精确替换
new_seg = seg.replace(old_item, new_item, 1)
assert new_seg.count(new_item) == 1
s = s[:j] + new_seg + s[k + 1:]

# WPN_AX / WPN_AY
def patch_arr(txt, name, idx, oldv, newv):
    m = re.search(r'var ' + name + r' = \[([^\]]+)\];', txt)
    assert m, name
    vals = m.group(1).split(',')
    assert len(vals) == 14, len(vals)
    assert vals[idx] == oldv, (name, vals[idx], oldv)
    vals[idx] = newv
    newline = 'var ' + name + ' = [' + ','.join(vals) + '];'
    return txt[:m.start()] + newline + txt[m.end():]

s = patch_arr(s, 'WPN_AX', 12, '0.6893', '0.6464')
s = patch_arr(s, 'WPN_AY', 12, '0.5509', '0.5405')
assert s.count("var HTML_VER='253';") == 1
s = s.replace("var HTML_VER='253';", "var HTML_VER='254';", 1)
io.open(DAO, 'w', encoding='utf-8', newline='').write(s)
shutil.copy2(DAO, DAB)  # 随身版与 assets/dao.html 保持同一份
print('dao.html patched, len', len(s), 'md5', hashlib.md5(open(DAO, 'rb').read()).hexdigest())

# ---------- 2. pet.cs ----------
p = io.open(PET, encoding='utf-8', newline='').read()
backup(PET)
assert p.count('public const int APP_VER = 253;') == 1
p = p.replace('public const int APP_VER = 253;', 'public const int APP_VER = 254;', 1)
assert p.count('static readonly float[] WPN_AX = {') == 1
old_ax = 'static readonly float[] WPN_AX = { 0.7326f, 0.3900f, 0.5500f, 0.7378f, 0.7108f, 0.7278f, 0.6452f, 0.7532f, 0.6900f, 0.7537f, 0.4600f, 0.8482f, 0.6893f, 0.7536f };'
new_ax = 'static readonly float[] WPN_AX = { 0.7326f, 0.3900f, 0.5500f, 0.7378f, 0.7108f, 0.7278f, 0.6452f, 0.7532f, 0.6900f, 0.7537f, 0.4600f, 0.8482f, 0.6643f, 0.7536f };'
old_ay = 'static readonly float[] WPN_AY = { 0.5400f, 0.4400f, 0.3650f, 0.5255f, 0.5092f, 0.5242f, 0.5195f, 0.5349f, 0.5250f, 0.5157f, 0.4250f, 0.5455f, 0.5509f, 0.5349f };'
new_ay = 'static readonly float[] WPN_AY = { 0.5400f, 0.4400f, 0.3650f, 0.5255f, 0.5092f, 0.5242f, 0.5195f, 0.5349f, 0.5250f, 0.5157f, 0.4250f, 0.5455f, 0.4844f, 0.5349f };'
assert p.count(old_ax) == 1 and p.count(old_ay) == 1
p = p.replace(old_ax, new_ax).replace(old_ay, new_ay)
io.open(PET, 'w', encoding='utf-8', newline='').write(p)
print('pet.cs patched')

# ---------- 3. AndroidManifest.xml ----------
m = io.open(MAN, encoding='utf-8', newline='').read()
backup(MAN)
assert m.count('android:versionCode="253"') == 1 and m.count('android:versionName="2.53"') == 1
m = m.replace('android:versionCode="253"', 'android:versionCode="254"').replace('android:versionName="2.53"', 'android:versionName="2.54"')
io.open(MAN, 'w', encoding='utf-8', newline='').write(m)
print('AndroidManifest patched')
