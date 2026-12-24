# -*- coding: utf-8 -*-
# v5.0 灵兽/动物重构：把 Life 模块里 7 种旧 primitive 动物（鹿/兔/牛/羊/鸡/犬/龙）换入手办质感新版
import io, hashlib, sys, os
V49 = '/home/user/道/游戏/角色动作_v49_20261222/万象世界_v49.html'
S = '/home/user/道/游戏/灵兽重构_v50_20261222/'
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
s = io.open(V49, encoding='utf-8').read()
js = io.open(S + '_animals_v50.js', encoding='utf-8').read()
a = s.index('    function makeDeer(){')
b = s.index('    var BUILD = { elf:makeElf,')
s = s[:a] + js + '\n\n' + s[b:]
# 标题
old_t = s[s.index('<title>') + 7 : s.index('</title>')]
new_t = '道 · 万象世界 v5.0（灵兽重构 · 手办质感 7 种动物：梅花鹿/雪兔/水牛/绵羊/芦花鸡/柴犬/青龙——PBR+环境反射+512×2 程序化毛皮/鳞片/卷毛/羽纹贴图+眼白虹膜高光+鹿角/弯角/须/爪/冠；行人关节动作+主角立绘动作沿用 v4.9 · 建筑/车辆/雨隘五怪/人形四角沿用前版）'
s = s.replace('<title>' + old_t + '</title>', '<title>' + new_t + '</title>', 1)
# 暴露 BUILD 供判据构造
old_e = "_vis: function(){ return curKey; }, _spawn: spawn,"
new_e = "_vis: function(){ return curKey; }, _build: BUILD, _live: live, _groups: groups, _spawn: spawn,"
assert old_e in s
s = s.replace(old_e, new_e, 1)
out = S + '万象世界_v50.html'
io.open(out, 'w', encoding='utf-8').write(s)
io.open(D + '万象世界_v50.html', 'w', encoding='utf-8').write(s)
if '--final' in sys.argv:
    io.open(D + '万象世界.html', 'w', encoding='utf-8').write(s)
print('v50', len(s.encode('utf-8')), hashlib.md5(s.encode('utf-8')).hexdigest())
