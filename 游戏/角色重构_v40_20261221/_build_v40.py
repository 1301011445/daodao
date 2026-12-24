# -*- coding: utf-8 -*-
# v4.0 构建：读 万象世界_v39.html → 换入 DaoFig v4.0 套件 → 打“朝向只认走路方向”补丁 → 写 v40
import io, hashlib, re
S = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
W = '/home/user/道/游戏/角色重构_v40_20261221/'
s = io.open(S + '万象世界_v39.html', encoding='utf-8').read()
fig = io.open(W + 'figkit_v40.js', encoding='utf-8').read()
assert '</script' not in fig.lower()

# 1) 换 kit
m = re.search(r'<script id="dao-figkit-v39">.*?</script>', s, flags=re.S)
assert m, 'kit block not found'
s = s[:m.start()] + '<script id="dao-figkit-v40">\n/* DaoFig v4.0 · 手办质感九角（4 人形 + 5 雨隘）· 朝向只认走路方向 */\n' + fig + '\n</script>' + s[m.end():]
assert 'dao-figkit-v39' not in s

def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90])
    s = s.replace(old, new)

# 2) 怪物出生：不再统一 rotation.y = Math.PI（那是正对出生点来路/玩家）
rep("    rig.root.position.set(d[1], rig.baseY, d[2]); rig.root.rotation.y = Math.PI;",
    "    rig.root.position.set(d[1], rig.baseY, d[2]); rig.root.rotation.y = d[3];   // v4.0：出生朝向按各自种子，不统一面向玩家来路")
rep("monsters.push({ rig:rig, root:rig.root, kind:d[0], name:c.name, x:d[1], z:d[2], hx:d[1], hz:d[2], yaw:Math.PI,",
    "monsters.push({ rig:rig, root:rig.root, kind:d[0], name:c.name, x:d[1], z:d[2], hx:d[1], hz:d[2], yaw:d[3], px:d[1], pz:d[2],")

# 3) 怪物每帧朝向
rep("""      var wy = (m.state === 'chase' || m.state === 'attack' || m.state === 'hit') ? Math.atan2(dx, dz) : Math.PI;
      var dy = wy - m.yaw; while (dy > Math.PI) dy -= Math.PI*2; while (dy < -Math.PI) dy += Math.PI*2;
      m.yaw += dy * Math.min(1, dt*6);""",
    """      // v4.0 朝向：只认走路方向——追击/回巢按本帧实际位移方向转身；出手/前摇/受击才看玩家；站定保持上一朝向
      var mvx = m.x - (m.px == null ? m.x : m.px), mvz = m.z - (m.pz == null ? m.z : m.pz);
      var mspd = Math.sqrt(mvx*mvx + mvz*mvz) / Math.max(dt, 1e-4);
      var wy = m.yaw;
      if (m.state === 'attack' || m.state === 'hit' || m.state === 'pre') wy = Math.atan2(dx, dz);
      else if (mspd > 0.2) wy = Math.atan2(mvx, mvz);
      m.px = m.x; m.pz = m.z;
      var dy = wy - m.yaw; while (dy > Math.PI) dy -= Math.PI*2; while (dy < -Math.PI) dy += Math.PI*2;
      m.yaw += dy * Math.min(1, dt*6);""")

# 4) 行人不再见人就转头看玩家
rep("""          var want = dist < 4.2 ? Math.atan2(ddx, ddz) : (a.homeYaw == null ? a.rig.root.rotation.y : a.homeYaw);
          if (a.homeYaw == null) a.homeYaw = a.rig.root.rotation.y;""",
    """          // v4.0：行人不再走近就扭头盯玩家，只保持自己的原朝向
          if (a.homeYaw == null) a.homeYaw = a.rig.root.rotation.y;
          var want = a.homeYaw;""")

# 5) 3D 主角：按位移方向转身
rep("""    hero.rotation.y = look.yaw;                // 模型正面 +Z，朝前进方向
    hero.rotation.z = anim.tilt * 0.6;
    pstat.inv""",
    """    hero.rotation.z = anim.tilt * 0.6;
    pstat.inv""")
rep("""    hero.rotation.y = look.yaw;                // 面朝前进方向（模型正面为 +Z）
    hero.rotation.z = anim.tilt * 0.6;         // 侧移时整体侧倾""",
    """    // v4.0 朝向：3D 主角只按实际走路方向转身（W 背对镜头前进 / S 转向镜头 / A D 侧身），不再死锁镜头方向
    if (anim.heroYaw == null) anim.heroYaw = look.yaw;
    if (walking && player.speed > 0.6 && (Math.abs(mvF) > 0.05 || Math.abs(mvR) > 0.05)){
      anim.moveYaw = Math.atan2(Math.sin(look.yaw)*mvF + Math.cos(look.yaw)*mvR, Math.cos(look.yaw)*mvF - Math.sin(look.yaw)*mvR);
    }
    if (anim.moveYaw != null){
      var hdy = anim.moveYaw - anim.heroYaw; while (hdy > Math.PI) hdy -= Math.PI*2; while (hdy < -Math.PI) hdy += Math.PI*2;
      anim.heroYaw += hdy * Math.min(1, dt * 12);
    } else { anim.heroYaw = look.yaw; }
    hero.rotation.y = anim.heroYaw;
    hero.rotation.z = anim.tilt * 0.6;         // 侧移时整体侧倾""")

# 5b) 出生种子避开「≈π」（3.1 几乎就是正对来路）
rep("[ 'shi', 0.0, -27.2, 3.1 ]", "[ 'shi', 0.0, -27.2, 2.3 ]")

# 5c) v4.0.1：2D 立绘朝向跟随控制方向并「停步保持最后朝向」；3D 主角停步不再回正
rep("""    var facing = 'front', flipX = 1;
    if (mode === 'walk'){
      if (Math.abs(mvF) >= Math.abs(mvR)){ facing = (mvF > 0) ? 'back' : 'front'; }      // W 远离镜头→背面；S 朝镜头→正面
      else { facing = 'side'; flipX = (mvR > 0) ? 1 : -1; }                              // D 向右走；A 向右走镜像
    }""",
"""    // v4.0.1 朝向只认控制方向：W 背 / S 面 / A 左 / D 右；减速无输入时沿用上一朝向；停步也保持最后朝向（不再弹回正面）
    if (anim.face == null){ anim.face = 'front'; anim.faceFlip = 1; }
    if (mode === 'walk' && (Math.abs(mvF) + Math.abs(mvR)) > 0){
      if (Math.abs(mvF) >= Math.abs(mvR)){ anim.face = (mvF > 0) ? 'back' : 'front'; anim.faceFlip = 1; }   // W 远离镜头→背面；S 朝镜头→正面
      else { anim.face = 'side'; anim.faceFlip = (mvR > 0) ? 1 : -1; }                                      // D 向右走；A 向左走镜像
    }
    var facing = anim.face, flipX = anim.faceFlip;""")
rep("""    if (anim.moveYaw != null){
      var hdy = anim.moveYaw - anim.heroYaw; while (hdy > Math.PI) hdy -= Math.PI*2; while (hdy < -Math.PI) hdy += Math.PI*2;
      anim.heroYaw += hdy * Math.min(1, dt * 12);
    } else { anim.heroYaw = look.yaw; }""",
"""    if (anim.moveYaw != null){
      var hdy = anim.moveYaw - anim.heroYaw; while (hdy > Math.PI) hdy -= Math.PI*2; while (hdy < -Math.PI) hdy += Math.PI*2;
      anim.heroYaw += hdy * Math.min(1, dt * 12);
    }   // v4.0.1：停步不再回正到镜头方向——保留最后一次走路方向（初始才用 look.yaw）""")

# 6) 标题
rep('<title>道 · 万象世界 v3.9（角色重构 · DaoFig 手办质感九角 ·', '<title>道 · 万象世界 v4.0（角色重构 v4 · 手办质感九角·朝向只认走路方向 ·')

io.open(S + '万象世界_v40.html', 'w', encoding='utf-8').write(s)
io.open(S + '万象世界.html', 'w', encoding='utf-8').write(s)
b = s.encode('utf-8')
print('v40', len(b), hashlib.md5(b).hexdigest())
for k in ['dao-figkit-v40', 'rotation.y = d[3]', 'px:d[1], pz:d[2]', 'var wy = m.yaw;', 'var want = a.homeYaw;', 'anim.heroYaw', 'rotation.y = Math.PI;']:
    print(' ', k, s.count(k))