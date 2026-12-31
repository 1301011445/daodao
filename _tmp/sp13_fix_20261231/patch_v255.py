# -*- coding: utf-8 -*-
"""2026-12-31 v255：手机端 sp13 青衫少女立绘去脚下白影并重标手位
  ① dao.html 的 FACES[13] 旧图（脚下大片白色地面阴影）换成由桌面干净母版 face_13.png 重制的 280x420 webp
  ② WPN_AX/WPN_AY[13] 按真实右手掌心重标（手机 0.6959/0.5449，桌面 0.6969/0.5483）
  ③ HTML_VER/APP_VER/AndroidManifest 253...->255
"""
import io, os, re, shutil, hashlib, base64

ROOT = r'F:\Daodao'
BAK = os.path.join(ROOT, r'_bak\v255_20261231')
os.makedirs(BAK, exist_ok=True)
DAO = os.path.join(ROOT, r'src\_apk\assets\dao.html')
PORT = os.path.join(ROOT, r'道-随身版.html')
PET = os.path.join(ROOT, r'src\桌面分身\pet.cs')
MAN = os.path.join(ROOT, r'src\_apk\AndroidManifest.xml')
NEWWEBP = os.path.join(ROOT, r'_tmp\sp13_fix_20261231\FACES_13_new_q92.webp')


def backup(p):
    dst = os.path.join(BAK, os.path.basename(p) + '.bak_20261231_v255')
    if not os.path.exists(dst):
        shutil.copy2(p, dst)


# ---------- 1. dao.html ----------
s = io.open(DAO, encoding='utf-8', newline='').read()
backup(DAO)
i = s.find('var FACES = [')
j = s.find('[', i)
depth = 0; k = j; instr = False; q = ''
while k < len(s):
    c = s[k]
    if instr:
        if c == q: instr = False
        k += 1; continue
    if c in '"\'':
        instr = True; q = c
    elif c == '[':
        depth += 1
    elif c == ']':
        depth -= 1
        if depth == 0: break
    k += 1
seg = s[j:k + 1]
items = re.findall(r'"[^"]*"', seg[1:-1])
assert len(items) == 14, len(items)
old_item = items[13]
assert old_item.startswith('"data:image/webp;base64,'), old_item[:60]
b64 = base64.b64encode(open(NEWWEBP, 'rb').read()).decode('ascii')
new_item = '"data:image/webp;base64,%s"' % b64
assert seg.count(old_item) == 1
new_seg = seg.replace(old_item, new_item, 1)
s = s[:j] + new_seg + s[k + 1:]


def patch_num_array(txt, name, idx, oldv, newv):
    m = re.search(r'var ' + name + r' = \[([^\]]+)\];', txt)
    assert m, name
    vals = m.group(1).split(',')
    assert len(vals) == 14, (name, len(vals))
    assert vals[idx] == oldv, (name, idx, vals[idx], oldv)
    vals[idx] = newv
    return txt[:m.start()] + 'var ' + name + ' = [' + ','.join(vals) + '];' + txt[m.end():]


s = patch_num_array(s, 'WPN_AX', 13, '0.7536', '0.6959')
s = patch_num_array(s, 'WPN_AY', 13, '0.5349', '0.5449')
assert s.count("var HTML_VER='254';") == 1
s = s.replace("var HTML_VER='254';", "var HTML_VER='255';", 1)
io.open(DAO, 'w', encoding='utf-8', newline='').write(s)
shutil.copy2(DAO, PORT)
print('dao.html patched len', len(s), 'md5', hashlib.md5(open(DAO, 'rb').read()).hexdigest())

# ---------- 2. pet.cs ----------
p = io.open(PET, encoding='utf-8', newline='').read()
backup(PET)
assert p.count('public const int APP_VER = 254;') == 1
p = p.replace('public const int APP_VER = 254;', 'public const int APP_VER = 255;', 1)
old_ax = 'static readonly float[] WPN_AX = { 0.7326f, 0.3900f, 0.5500f, 0.7378f, 0.7108f, 0.7278f, 0.6452f, 0.7532f, 0.6900f, 0.7537f, 0.4600f, 0.8482f, 0.6614f, 0.7536f };'
new_ax = 'static readonly float[] WPN_AX = { 0.7326f, 0.3900f, 0.5500f, 0.7378f, 0.7108f, 0.7278f, 0.6452f, 0.7532f, 0.6900f, 0.7537f, 0.4600f, 0.8482f, 0.6614f, 0.6969f };'
old_ay = 'static readonly float[] WPN_AY = { 0.5400f, 0.4400f, 0.3650f, 0.5255f, 0.5092f, 0.5242f, 0.5195f, 0.5349f, 0.5250f, 0.5157f, 0.4250f, 0.5455f, 0.5281f, 0.5349f };'
new_ay = 'static readonly float[] WPN_AY = { 0.5400f, 0.4400f, 0.3650f, 0.5255f, 0.5092f, 0.5242f, 0.5195f, 0.5349f, 0.5250f, 0.5157f, 0.4250f, 0.5455f, 0.5281f, 0.5483f };'
assert p.count(old_ax) == 1 and p.count(old_ay) == 1
p = p.replace(old_ax, new_ax).replace(old_ay, new_ay)
io.open(PET, 'w', encoding='utf-8', newline='').write(p)
print('pet.cs patched')

# ---------- 3. AndroidManifest.xml ----------
m = io.open(MAN, encoding='utf-8', newline='').read()
backup(MAN)
assert m.count('android:versionCode="254"') == 1 and m.count('android:versionName="2.54"') == 1
m = m.replace('android:versionCode="254"', 'android:versionCode="255"').replace('android:versionName="2.54"', 'android:versionName="2.55"')
io.open(MAN, 'w', encoding='utf-8', newline='').write(m)
print('AndroidManifest patched')
