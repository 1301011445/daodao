# -*- coding: utf-8 -*-
# v4.8 行人重构：读 v47 → 用 _ped_v48.js 的「手办质感 · 商业级」行人替换 v2.9 的 18 件低模 person()；
#   walkSwing / 三场景调用点 / 合批接口（userData.walk）不变。--final 时才覆盖 万象世界.html
import io, hashlib, sys
D = '/home/user/道/游戏/行人重构_v48_20261221/'
S = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
s = io.open(S + '万象世界_v47.html', encoding='utf-8').read()
PED = io.open(D + '_ped_v48.js', encoding='utf-8').read().rstrip('\n')

def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:140])
    s = s.replace(old, new)

# ① 标题
rep('道 · 万象世界 v4.7（车辆重构 · ', '道 · 万象世界 v4.8（行人重构 · 手办质感商业级行人：Lathe 躯干/圆领立领门襟纽扣腰带/百褶裙/眼白虹膜贴图五官/发丝贴图发型/掌指/短袜皮鞋，按材质合批 · 车辆重构 · ')

# ② person() + walkSwing 整段替换
a = '    // v2.9 人物形象 v2：'
i = s.find(a); assert i > 0 and s.count(a) == 1
b = '// ===== v4.7 车辆重构：'
j = s.find(b, i); assert j > i
s = s[:i] + PED + '\n' + s[j:]

out = D + '万象世界_v48.html'
io.open(out, 'w', encoding='utf-8').write(s)
io.open(S + '万象世界_v48.html', 'w', encoding='utf-8').write(s)
if '--final' in sys.argv:
    io.open(S + '万象世界.html', 'w', encoding='utf-8').write(s)
print('v48', len(s.encode('utf-8')), hashlib.md5(s.encode('utf-8')).hexdigest())