# -*- coding: utf-8 -*-
# v4.6 形象朝向：主角「游戏形象」永不面对镜头（2D 立绘与 3D 模型同一套规则）
#   ① 2D 立绘：anim.face 初值 'back'（出生/待机即背面）；W 前行→背面，S 后退→仍背面（倒退走，不再翻正面），A/D 横移→侧身镜像
#   ② 2D 立绘：切角色 Roles.apply / 下坐骑 toggleRide / 初始 sprite 贴图 不再回落到正面站姿图，按当前 anim.face 选背面/侧面
#   ③ 3D 主角：朝改为「相机相对」——anim.faceRel ∈ {0(背对), ±π/2(侧身)}，heroYaw 始终追 look.yaw + faceRel；
#      转镜头时主角跟着同向转，永远只露背/侧，S 也背对镜头倒退走（不再 180° 转身面向镜头）
#   ④ 切场景 World.setZone：重置为背面（面向新场景）、heroYaw 归位
#   ⑤ 标题 v4.6
import io, hashlib
D = '/home/user/道/游戏/形象朝向_v46_20261221/'
S = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
s = io.open(S + '万象世界_v45.html', encoding='utf-8').read()

def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:120])
    s = s.replace(old, new)

# ---------- ⑤ 标题 ----------
rep('道 · 万象世界 v4.5（建筑重构 · ', '道 · 万象世界 v4.6（形象朝向 · 主角形象永不面对镜头：出生/待机/切场景/切角色默认背面，W 前 S 后都背面、A D 才侧身，3D 主角只随镜头同向转身 · 建筑重构 · ')

# ---------- ② 初始 sprite 贴图 = 背面 ----------
rep('''  var sprite = new THREE.Sprite(new THREE.SpriteMaterial({
    map:texGirl, transparent:true,''', '''  var sprite = new THREE.Sprite(new THREE.SpriteMaterial({
    map:texDirGirlBack, transparent:true,''')
rep('''  sprite.scale.set(GIRL_SX, spriteH, 1);
  texGirl.addEventListener''', '''  sprite.scale.set(DIR_GIRL_BACK_SX, spriteH, 1);   // v4.6：初始立绘=背面（不面对镜头）
  texGirl.addEventListener''')

# ---------- ② 切角色：按 anim.face 刷新立绘，不再回正面 ----------
rep('''          if (player && player.ride){ sprite.material.map = roleRideTex(); }
          else if (anim.mode === 'walk' && !roleNoWalk()){ sprite.material.map = texWalk; sprite.scale.set(0.975, spriteH, 1); }
          else { sprite.material.map = roleStandTex(); sprite.scale.set(R.boy ? BOY_SX : GIRL_SX, spriteH, 1); }''',
'''          // v4.6：切角色保持当前朝向——背面/侧面沿用四向立绘，绝不回落到正面站姿图
          if (player && player.ride){ sprite.material.map = roleRideTex(); }
          else if (anim.face === 'side'){ sprite.material.map = roleDirTex('side'); sprite.scale.set(roleDirSX('side') * (anim.faceFlip < 0 ? -1 : 1), spriteH, 1); }
          else { anim.face = 'back'; anim.faceFlip = 1; sprite.material.map = roleDirTex('back'); sprite.scale.set(roleDirSX('back'), spriteH, 1); }''')

# ---------- ② 下坐骑 ----------
rep("    sprite.material.map = player.ride ? roleRideTex() : roleStandTex();",
    "    sprite.material.map = player.ride ? roleRideTex() : roleDirTex(anim.face === 'side' ? 'side' : 'back');   // v4.6：下坐骑回到背/侧，不翻正面")

# ---------- ① 2D 立绘朝向规则 ----------
rep('''    // v4.0.1 朝向只认控制方向：W 背 / S 面 / A 左 / D 右；减速无输入时沿用上一朝向；停步也保持最后朝向（不再弹回正面）
    if (anim.face == null){ anim.face = 'front'; anim.faceFlip = 1; }
    if (mode === 'walk' && (Math.abs(mvF) + Math.abs(mvR)) > 0){
      if (Math.abs(mvF) >= Math.abs(mvR)){ anim.face = (mvF > 0) ? 'back' : 'front'; anim.faceFlip = 1; }   // W 远离镜头→背面；S 朝镜头→正面
      else { anim.face = 'side'; anim.faceFlip = (mvR > 0) ? 1 : -1; }                                      // D 向右走；A 向左走镜像
    }''',
'''    // v4.6 形象永不面对镜头：出生/待机默认就是背面；W 前行→背面，S 后退→仍背面（倒退走），只有横向为主（A/D）才侧身镜像；停步沿用上一朝向
    if (anim.face == null || anim.face === 'front'){ anim.face = 'back'; anim.faceFlip = 1; }
    if (mode === 'walk' && (Math.abs(mvF) + Math.abs(mvR)) > 0){
      if (Math.abs(mvR) > Math.abs(mvF)){ anim.face = 'side'; anim.faceFlip = (mvR > 0) ? 1 : -1; }        // D 向右走；A 向左走镜像
      else { anim.face = 'back'; anim.faceFlip = 1; }                                                       // W/S 一律背面示人（正面立绘不再出现）
    }''')

# ---------- ③ 3D 主角：相机相对朝向，永不转向镜头 ----------
rep('''    // v4.0 朝向：3D 主角只按实际走路方向转身（W 背对镜头前进 / S 转向镜头 / A D 侧身），不再死锁镜头方向
    if (anim.heroYaw == null) anim.heroYaw = look.yaw;
    if (walking && player.speed > 0.6 && (Math.abs(mvF) > 0.05 || Math.abs(mvR) > 0.05)){
      anim.moveYaw = Math.atan2(Math.sin(look.yaw)*mvF + Math.cos(look.yaw)*mvR, Math.cos(look.yaw)*mvF - Math.sin(look.yaw)*mvR);
    }
    if (anim.moveYaw != null){
      var hdy = anim.moveYaw - anim.heroYaw; while (hdy > Math.PI) hdy -= Math.PI*2; while (hdy < -Math.PI) hdy += Math.PI*2;
      anim.heroYaw += hdy * Math.min(1, dt * 12);
    }   // v4.0.1：停步不再回正到镜头方向——保留最后一次走路方向（初始才用 look.yaw）
    hero.rotation.y = anim.heroYaw;''',
'''    // v4.6 形象永不面对镜头：3D 主角改为「相对视线」朝向 —— faceRel ∈ {0 背对, +π/2 侧身朝右, -π/2 侧身朝左}
    //   W 前行/S 后退 → 背面（倒退走）；A/D 横移为主 → 侧身；转镜头时 heroYaw 跟着 look.yaw 同向转，任何时刻都只露背或侧，不转向镜头
    if (anim.faceRel == null) anim.faceRel = 0;
    if (walking && player.speed > 0.6 && (Math.abs(mvF) > 0.05 || Math.abs(mvR) > 0.05)){
      anim.faceRel = (Math.abs(mvR) > Math.abs(mvF)) ? ((mvR > 0 ? 1 : -1) * Math.PI / 2) : 0;   // 与 2D 立绘同一判据
    }
    anim.moveYaw = look.yaw + anim.faceRel;
    if (anim.heroYaw == null) anim.heroYaw = anim.moveYaw;
    var hdy = anim.moveYaw - anim.heroYaw; while (hdy > Math.PI) hdy -= Math.PI*2; while (hdy < -Math.PI) hdy += Math.PI*2;
    anim.heroYaw += hdy * Math.min(1, dt * 12);
    hero.rotation.y = anim.heroYaw;''')

# ---------- ④ 切场景重置背面 ----------
rep('''        i = Number(i); if (isNaN(i)) i = 0;
        apply(Math.max(0, Math.min(zones.length - 1, i)));
      },''',
'''        i = Number(i); if (isNaN(i)) i = 0;
        apply(Math.max(0, Math.min(zones.length - 1, i)));
        // v4.6：进新场景面向场景深处（背面朝镜头），3D 主角朝向随后与视线对齐
        if (typeof anim !== 'undefined' && anim){ anim.face = 'back'; anim.faceFlip = 1; anim.faceRel = 0; anim.heroYaw = null; }
      },''')

out = D + '万象世界_v46.html'
io.open(out, 'w', encoding='utf-8').write(s)
io.open(S + '万象世界_v46.html', 'w', encoding='utf-8').write(s)
io.open(S + '万象世界.html', 'w', encoding='utf-8').write(s)
print('v46', len(s.encode('utf-8')), hashlib.md5(s.encode('utf-8')).hexdigest())
