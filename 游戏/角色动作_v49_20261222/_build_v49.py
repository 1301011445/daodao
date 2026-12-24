# -*- coding: utf-8 -*-
# v4.9 角色动作优化：读 v48 → 换 _ped_v49.js（关节化行人：躯干组 + 膝/肘两组子关节 + 关节化步态 + 站定待机）
#   → 三场景调用点：root 高度贴地、起伏交给躯干组；学校跑步步态；城市等待改 pedIdle 待机
#   → 主角 2D 立绘动作：步态重心横移、侧行前倾、出招/施法前冲、落地缓冲、滞空拉伸
import io, hashlib, sys
D = '/home/user/道/游戏/角色动作_v49_20261222/'
S = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
s = io.open(S + '万象世界_v48.html', encoding='utf-8').read()
PED = io.open(D + '_ped_v49.js', encoding='utf-8').read().rstrip('\n')

def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:160])
    s = s.replace(old, new)

# ① 标题
rep('道 · 万象世界 v4.8（行人重构 · ', '道 · 万象世界 v4.9（角色动作优化 · 关节化行人：髋-膝/肩-肘两段关节+躯干组起伏前倾扭肩+站定呼吸张望 · 主角立绘重心横移/侧行前倾/出招前冲/落地缓冲 · 行人重构 · ')

# ② 行人整段替换
a = s.index('// ===== v4.8 行人重构：')
b = s.index('// ===== v4.7 车辆重构：', a)
s = s[:a] + PED + '\n' + s[b:]

# ③ 三场景调用点
rep('          pds.g.position.y = 0.16 + Math.abs(Math.sin(t * 5 + pds.ph)) * 0.022;',
    '          pds.g.position.y = 0.16;   // v4.9：根高度贴地，起伏交给躯干组（walkSwing）')
rep('          u.g.position.set(Math.cos(u.a) * 20, 0.04 + Math.abs(Math.sin(u.a * 6)) * 0.02, -12 + Math.sin(u.a) * 13.2);',
    '          u.g.position.set(Math.cos(u.a) * 20, 0.04, -12 + Math.sin(u.a) * 13.2);   // v4.9：根贴地，起伏交给躯干组')
rep('          walkSwing(u.g, u.a * 34, 0.72); });',
    '          walkSwing(u.g, u.a * 34, 0.72, { run:true }); });   // v4.9：学校操场跑步步态')
rep('          g.position.set(p2.x, baseY + (moving ? Math.abs(Math.sin(t * 5.2 + p2.ph)) * 0.018 : 0), p2.z);',
    '          g.position.set(p2.x, baseY, p2.z);   // v4.9：根贴地，起伏/待机交给躯干组')
rep('          else { var wk = g.userData.walk; wk.legs[0].rotation.x = wk.legs[1].rotation.x = wk.arms[0].rotation.x = wk.arms[1].rotation.x = 0; }',
    '          else pedIdle(g, t, p2.ph);   // v4.9：站定呼吸/重心轻移/转头张望，不再四肢硬归零')

# ④ 主角 2D 立绘动作
# ③b 合批根矩阵刷新（v4.9 修潜在 bug）：rigWalk 先 updateMatrixWorld(true)，否则父组 matrixWorld 还是单位阵，合并出的几何会带世界位移
rep('''    function rigWalk(g){
      if (!g) return null;
      var protect = {};''',
'''    function rigWalk(g){
      if (!g) return null;
      try { g.updateMatrixWorld(true); } catch(e){}   // v4.9：先刷新根矩阵，子组合批的 parent 逆矩阵才是对的
      var protect = {};''')

# ④ 主角 2D 立绘动作
rep('''    var lat = (r ? 1 : 0) - (l ? 1 : 0);
    var tiltWant = player.ride ? lat * 0.06 : lat * 0.12;
    anim.tilt += (tiltWant - anim.tilt) * Math.min(1, dt * 5.5);
    var rock = anim.tilt, bobY = 0, sq = 1;
    if (mode === 'walk'){
      anim.phase += dt * (1.6 + player.speed * 0.42) * (running ? 1.35 : 1);
      var wv = Math.sin(anim.phase * 8);
      bobY = Math.abs(wv) * 0.05 * (running ? 1.25 : 1.0);    // 步伐上下起伏
      rock += wv * 0.045;                                      // 步伐左右轻摆
      sq = 1 - Math.abs(wv) * 0.022;                           // 落步压身
    } else if (mode === 'ride'){''',
'''    var lat = (r ? 1 : 0) - (l ? 1 : 0);
    var tiltWant = player.ride ? lat * 0.06 : lat * 0.12;
    anim.tilt += (tiltWant - anim.tilt) * Math.min(1, dt * 5.5);
    var rock = anim.tilt, bobY = 0, sq = 1, swayX = 0, lungeF = 0;
    // v4.9 落地缓冲：离地 >8cm 后再着地才触发压身回弹
    anim.jyPrev = anim.jyPrev || 0;
    if (player.jy <= 0 && anim.jyPrev > 0.08) anim.landT = 0.20;
    anim.jyPrev = player.jy;
    anim.landT = Math.max(0, (anim.landT || 0) - dt);
    if (mode === 'walk'){
      anim.phase += dt * (1.6 + player.speed * 0.42) * (running ? 1.35 : 1);
      var wv = Math.sin(anim.phase * 8), wv2 = Math.sin(anim.phase * 4);
      bobY = Math.abs(wv) * 0.05 * (running ? 1.25 : 1.0);    // 步伐上下起伏
      rock += wv * 0.045 * (running ? 1.3 : 1);                // 步伐左右轻摆（跑更明显）
      swayX = wv2 * (running ? 0.026 : 0.016);                 // v4.9：重心左右平移
      if (facing === 'side') rock += -flipX * (running ? 0.065 : 0.038);   // v4.9：侧身行走前倾入行进方向
      sq = 1 - Math.abs(wv) * 0.022;                           // 落步压身
      if (running) sq *= 0.985;
    } else if (mode === 'ride'){''')
rep('''      sq = 1 + Math.sin(t * 1.8) * 0.007;                      // 站立呼吸
      rock += Math.sin(t * 0.9) * 0.012;                       // 站立轻晃（不再是死图）
    }
    if (mode !== 'ride' && use2DNow){
      // v2.8 三段连斩：右劈（向右压）→ 左横扫（向左压）→ 旋身斩（转半圈 + 沉身）
      if (pstat.atkT >= 0){
        var au = Math.min(1, pstat.atkT / pstat.atkDur), asw = Math.sin(au * Math.PI);
        if (pstat.atkStage === 0){ rock += asw * 0.30; }
        else if (pstat.atkStage === 1){ rock -= asw * 0.30; }
        else { rock += Math.sin(au * Math.PI * 2) * 0.42; sq *= 1 - asw * 0.05; bobY += asw * 0.10; }
      }
      // v2.8 施法：御风前倾压低 / 星火展身前推 / 定身符抬身落符
      if (pstat.castT >= 0){
        var cu = Math.min(1, pstat.castT / pstat.castDur), csw = Math.sin(cu * Math.PI);
        if (pstat.castKind === 'dash'){ rock += csw * 0.34; sq *= 1 - csw * 0.07; }
        else if (pstat.castKind === 'star'){ rock += csw * 0.16; sq *= 1 + csw * 0.06; bobY += csw * 0.06; }
        else if (pstat.castKind === 'seal'){ bobY += csw * 0.16; sq *= 1 - csw * 0.04; }
      }
      if (performance.now() < (window.__waveUntil || 0)) rock += Math.sin(t * 15) * 0.075;          // 挥手摇摆
    }
    sprite.material.rotation = rock;
    sprite.scale.set(sw * flipX, sh * sq, 1);''',
'''      sq = 1 + Math.sin(t * 1.8) * 0.007;                      // 站立呼吸
      rock += Math.sin(t * 0.9) * 0.012;                       // 站立轻晃（不再是死图）
      bobY += Math.max(0, Math.sin(t * 1.8)) * 0.006;          // v4.9：待机呼吸起伏（微）
    }
    if (anim.landT > 0) sq *= 1 - Math.sin(Math.min(1, anim.landT / 0.20) * Math.PI) * 0.085;   // v4.9：落地缓冲压身
    if (player.jy > 0.05) sq *= 1.035;                                                          // v4.9：滞空拉伸
    if (mode !== 'ride' && use2DNow){
      // v2.8 三段连斩：右劈（向右压）→ 左横扫（向左压）→ 旋身斩（转半圈 + 沉身）；v4.9 加沿视线前冲
      if (pstat.atkT >= 0){
        var au = Math.min(1, pstat.atkT / pstat.atkDur), asw = Math.sin(au * Math.PI);
        if (pstat.atkStage === 0){ rock += asw * 0.30; lungeF = asw * 0.20; }
        else if (pstat.atkStage === 1){ rock -= asw * 0.30; lungeF = asw * 0.16; }
        else { rock += Math.sin(au * Math.PI * 2) * 0.42; sq *= 1 - asw * 0.05; bobY += asw * 0.10; lungeF = asw * 0.30; }
      }
      // v2.8 施法：御风前倾压低 / 星火展身前推 / 定身符抬身落符；v4.9：御风前冲、星火微后坐
      if (pstat.castT >= 0){
        var cu = Math.min(1, pstat.castT / pstat.castDur), csw = Math.sin(cu * Math.PI);
        if (pstat.castKind === 'dash'){ rock += csw * 0.34; sq *= 1 - csw * 0.07; lungeF = csw * 0.24; }
        else if (pstat.castKind === 'star'){ rock += csw * 0.16; sq *= 1 + csw * 0.06; bobY += csw * 0.06; lungeF = -csw * 0.05; }
        else if (pstat.castKind === 'seal'){ bobY += csw * 0.16; sq *= 1 - csw * 0.04; }
      }
      if (performance.now() < (window.__waveUntil || 0)) rock += Math.sin(t * 15) * 0.075;          // 挥手摇摆
    }
    sprite.material.rotation = rock;
    sprite.scale.set(sw * flipX, sh * sq, 1);''')
rep('''      sprite.position.set(player.x, 0.98 + bobY + player.jy, player.z);
    }
    anim.pulse *= Math.exp(-13 * dt);''',
'''      // v4.9：走路重心横移（相机右向）+ 出招/御风前冲（沿视线前方）
      var rvx = Math.cos(look.yaw), rvz = -Math.sin(look.yaw), fvx = Math.sin(look.yaw), fvz = Math.cos(look.yaw);
      sprite.position.set(player.x + rvx * swayX + fvx * lungeF, 0.98 + bobY + player.jy, player.z + rvz * swayX + fvz * lungeF);
    }
    anim.pulse *= Math.exp(-13 * dt);''')

out = D + '万象世界_v49.html'
io.open(out, 'w', encoding='utf-8').write(s)
io.open(S + '万象世界_v49.html', 'w', encoding='utf-8').write(s)
if '--final' in sys.argv:
    io.open(S + '万象世界.html', 'w', encoding='utf-8').write(s)
print('v49', len(s.encode('utf-8')), hashlib.md5(s.encode('utf-8')).hexdigest())