# -*- coding: utf-8 -*-
# v3.9 构建：读 v38 → 注入 DaoFig v3.9 脚本 + 9 个构建函数改名并包成 DaoFig.make 调用 → 写 v39
import io, hashlib
S='/home/user/Doubao/chats/38460479976583170/道副本游戏/'
W='/home/user/道/游戏/角色重构_v39_20261221/'
s=io.open(S+'万象世界_v38.html',encoding='utf-8').read()
fig=io.open(W+'figkit_v39.js',encoding='utf-8').read()
assert '</script' not in fig.lower()
for k,fn in [('elf','makeElf'),('mage','makeMage'),('zombie','makeZombie'),('immortal','makeImmortal'),('xiao','makeXiao'),('san','makeSan'),('shi','makeShi'),('deng','makeDeng'),('kite','makeKite')]:
    old='function %s(){'%fn
    assert s.count(old)==1, fn
    s=s.replace(old,"function %s(){ return DaoFig.make('%s'); }\n    function _old_%s(){"%(fn,k,fn),1)
marker='</script>\n<script>\n'; i=s.find(marker, 2174000); assert i>0
s=s[:i]+'</script>\n<script id="dao-figkit-v39">\n/* DaoFig v3.9 · 手办质感九角（4 人形 + 5 雨隘） */\n'+fig+'\n</script>\n<script>\n'+s[i+len(marker):]
s=s.replace('<title>道 · 万象世界 v3.8（界面精修 v1.8 · 符卡三色分层 · 界门六列','<title>道 · 万象世界 v3.9（角色重构 · DaoFig 手办质感九角 · 界面精修 v1.8 · 符卡三色分层 · 界门六列',1)
io.open(S+'万象世界_v39.html','w',encoding='utf-8').write(s)
io.open(S+'万象世界.html','w',encoding='utf-8').write(s)
b=s.encode('utf-8'); print(len(b), hashlib.md5(b).hexdigest())
