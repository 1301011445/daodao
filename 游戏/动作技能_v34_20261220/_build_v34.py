# -*- coding: utf-8 -*-
# v3.4 动作/技能 v1.4：雨隘五怪前摇技能（01 规划第二节）+ 丧尸倒地 3s 复起（定身/火可阻止）
# 读 v33 写 v34
import io

D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
s = io.open(D + '万象世界_v33.html', encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, ('count', s.count(a), a[:100])
    s = s.replace(a, b)


# 0) 标题
rep('v3.3（界面重做 · 墨金玻璃 HUD · 移动端重排 · 怪物精模 · ',
    'v3.4（动作技能 v1.4 · 雨隘五怪前摇技能 · 丧尸倒地复起 · 怪物精模 · ')

# 1) MonKit.make* 返回对象加 sk（01 规划第二节）
rep("cfg:{ name:'雨魈', hp:3, speed:2.35, dmg:12, range:1.45, aggro:5.6 } };",
    "cfg:{ name:'雨魈', hp:3, speed:2.35, dmg:12, range:1.45, aggro:5.6 }, sk:{ name:'扑咬', pre:0.30, cd:3.5, dmg:9, range:2.6, kind:'lunge' } };")
rep("cfg:{ name:'伞魅', hp:4, speed:1.95, dmg:16, range:1.7, aggro:6.2 } };",
    "cfg:{ name:'伞魅', hp:4, speed:1.95, dmg:16, range:1.7, aggro:6.2 }, sk:{ name:'掷土块', pre:0.40, cd:4.0, dmg:5, range:8.0, minR:3.0, kind:'throw' } };")
rep("cfg:{ name:'石敢当', hp:6, speed:1.5, dmg:22, range:1.9, aggro:6.6 } };",
    "cfg:{ name:'石敢当', hp:6, speed:1.5, dmg:22, range:1.9, aggro:6.6 }, sk:{ name:'捶地', pre:0.60, cd:6.0, dmg:12, range:3.0, radius:3.0, kb:1.5, kind:'slam' } };")
rep("cfg:{ name:'灯笼魅', hp:3, speed:2.05, dmg:13, range:1.55, aggro:6.4 } };",
    "cfg:{ name:'灯笼魅', hp:3, speed:2.05, dmg:13, range:1.55, aggro:6.4 }, sk:{ name:'灯焰', pre:0.50, cd:5.0, dmg:7, range:6.0, minR:2.0, half:0.61, burn:1.0, tickDmg:7, tickEvery:0.5, kind:'flame' } };")
rep("cfg:{ name:'纸鸢煞', hp:2, speed:3.15, dmg:10, range:1.5, aggro:7.4 } };",
    "cfg:{ name:'纸鸢煞', hp:2, speed:3.15, dmg:10, range:1.5, aggro:7.4 }, sk:{ name:'俯冲', pre:0.50, cd:5.0, dmg:11, range:9.0, minR:3.0, dist:6.0, kind:'dive' } };")

# 2) 怪物实例加技能状态字段
rep("      speed:c.speed, dmg:c.dmg, range:c.range, aggro:c.aggro, seed:d[3], dead:false, removed:false, kx:0, kz:0 });",
    "      speed:c.speed, dmg:c.dmg, range:c.range, aggro:c.aggro, seed:d[3], dead:false, removed:false, kx:0, kz:0, sk:rig.sk || null, skCD:1.4 + Math.random()*1.6, skT:0, skAimX:0, skAimZ:0, skAimYaw:0, skTX:0, skTZ:0, tele:null });")

# 3) hurtMon：受击/死亡时取消前摇、清预警
rep("""  function hurtMon(m, dmg, kx, kz){
    m.hp -= dmg; Snd.hit();
    m.kx = kx; m.kz = kz;
    if (m.hp <= 0){
      m.dead = true; m.state = 'die'; m.t = 0; Snd.die(); pstat.kills++;
      if (m.freezeRing){ scene.remove(m.freezeRing); m.freezeRing = null; m.frozen = 0; }""",
    """  function hurtMon(m, dmg, kx, kz){
    m.hp -= dmg; Snd.hit();
    m.kx = kx; m.kz = kz;
    if (m.state === 'pre'){ m.state = 'chase'; m.skT = 0; monTeleRemove(m); m.skCD = Math.max(m.skCD || 0, 1.2); }
    if (m.hp <= 0){
      m.dead = true; m.state = 'die'; m.t = 0; Snd.die(); pstat.kills++;
      monTeleRemove(m);
      if (m.freezeRing){ scene.remove(m.freezeRing); m.freezeRing = null; m.frozen = 0; }""")

# 4) 重写 updateMonsters：加 5 怪技能（前摇/预警/结算/弹道/灼烧）
i0 = s.find('  function updateMonsters(dt, t){')
i1 = s.find("  addEventListener('pointerdown', function(){ Snd.kick(); }, { passive:true });")
assert i0 > 0 and i1 > i0, (i0, i1)

NEW_AI = r'''  // ---------- v3.4 怪物技能（01_技能设置规划 第二节 · 雨隘五怪，全部带前摇） ----------
  var monProjs = [], monBurns = [];
  function monTeleRemove(m){
    if (m.tele){ scene.remove(m.tele); m.tele.traverse(function(c){ if (c.geometry) c.geometry.dispose(); if (c.material) c.material.dispose(); }); m.tele = null; m.teleKind = ''; }
  }
  function monTeleCreate(m){
    monTeleRemove(m);
    var sk = m.sk, kind = sk.kind, g = null;
    var matOpt = function(col, op){ return new THREE.MeshBasicMaterial({ color:col, transparent:true, opacity:op, side:THREE.DoubleSide, depthWrite:false }); };
    if (kind === 'lunge'){
      g = new THREE.Mesh(new THREE.RingGeometry(0.9, 2.3, 40), matOpt(0xff5a3a, 0.40)); g.rotation.x = -Math.PI/2; g.position.set(m.x, 0.16, m.z); m.teleKind = 'ring';
    } else if (kind === 'throw'){
      g = new THREE.Mesh(new THREE.RingGeometry(0.85, 1.35, 32), matOpt(0xffb44a, 0.55)); g.rotation.x = -Math.PI/2; g.position.set(m.skTX, 0.16, m.skTZ); m.teleKind = 'target';
    } else if (kind === 'slam'){
      g = new THREE.Group();
      var ring = new THREE.Mesh(new THREE.RingGeometry(2.55, 3.0, 48), matOpt(0xff3b30, 0.55)); ring.rotation.x = -Math.PI/2;
      var fill = new THREE.Mesh(new THREE.CircleGeometry(3.0, 36), matOpt(0xff3b30, 0.16)); fill.rotation.x = -Math.PI/2;
      g.add(ring); g.add(fill); g.position.set(m.x, 0.16, m.z); m.teleKind = 'slam';
    } else if (kind === 'flame'){
      var fg = new THREE.CircleGeometry(sk.range, 28, -sk.half, sk.half * 2);
      fg.rotateZ(m.skAimYaw - Math.PI/2); fg.rotateX(-Math.PI/2);
      g = new THREE.Mesh(fg, matOpt(0xff7a2e, 0.34)); g.position.set(m.x, 0.16, m.z); m.teleKind = 'cone';
    } else if (kind === 'dive'){
      var dg = new THREE.PlaneGeometry(1.6, sk.dist); dg.translate(0, sk.dist/2, 0); dg.rotateX(-Math.PI/2); dg.rotateY(Math.atan2(-m.skAimX, -m.skAimZ));
      g = new THREE.Mesh(dg, matOpt(0xff4a3a, 0.32)); g.position.set(m.x, 0.16, m.z); m.teleKind = 'line';
    }
    if (g){ g.renderOrder = 4; scene.add(g); m.tele = g; }
  }
  function monSkillReady(sk, dist){
    if (sk.kind === 'lunge' || sk.kind === 'slam') return dist < sk.range;
    return dist >= sk.minR && dist <= sk.range;
  }
  function startMonSkill(m, dx, dz, dist){
    var sk = m.sk; m.state = 'pre'; m.skT = 0; m.skAimX = dx / dist; m.skAimZ = dz / dist; m.skAimYaw = Math.atan2(dx, dz);
    if (sk.kind === 'throw'){ m.skTX = Math.max(-3.0, Math.min(3.0, player.x)); m.skTZ = Math.max(-30.5, Math.min(1.5, player.z)); }
    monTeleCreate(m);
    if (sk.kind === 'flame' || sk.kind === 'slam') Snd.hurt(); else Snd.dashSfx();
  }
  function resolveMonSkill(m, dx, dz, dist){
    var sk = m.sk, kind = sk.kind;
    if (kind === 'lunge'){
      m.x = Math.max(-3.2, Math.min(3.2, m.x + m.skAimX * 1.8)); m.z = Math.max(-30.5, Math.min(1.5, m.z + m.skAimZ * 1.8));
      var d2 = Math.sqrt((player.x - m.x)*(player.x - m.x) + (player.z - m.z)*(player.z - m.z));
      if (d2 <= 2.0) hurtPlayer(sk.dmg, m.x, m.z);
    } else if (kind === 'throw'){
      var pm = new THREE.Mesh(new THREE.DodecahedronGeometry(0.22, 0), new THREE.MeshStandardMaterial({ color:0x7a5a3a, roughness:0.95 }));
      pm.position.set(m.x, 1.2, m.z); scene.add(pm);
      monProjs.push({ mesh:pm, sx:m.x, sz:m.z, tx:m.skTX, tz:m.skTZ, t:0, dur:0.55, dmg:sk.dmg });
    } else if (kind === 'slam'){
      var d3 = Math.sqrt((player.x - m.x)*(player.x - m.x) + (player.z - m.z)*(player.z - m.z));
      if (d3 <= sk.radius){
        var ux = (player.x - m.x) / (d3 || 1), uz = (player.z - m.z) / (d3 || 1);
        hurtPlayer(sk.dmg, m.x, m.z);
        player.x = Math.max(-3, Math.min(3, player.x + ux * sk.kb)); player.z = Math.max(-31, Math.min(2, player.z + uz * sk.kb));
      }
      Snd.hit();
    } else if (kind === 'flame'){
      var d4 = Math.sqrt((player.x - m.x)*(player.x - m.x) + (player.z - m.z)*(player.z - m.z)) || 0.001;
      var dot = ((player.x - m.x) * m.skAimX + (player.z - m.z) * m.skAimZ) / d4;
      if (d4 <= sk.range && dot >= Math.cos(sk.half)){
        hurtPlayer(sk.dmg, m.x, m.z);
        monBurns.push({ t:0, next:sk.tickEvery, ticks:2, every:sk.tickEvery, dmg:sk.tickDmg, sx:m.x, sz:m.z });
      }
    } else if (kind === 'dive'){
      var tproj = Math.max(0, Math.min(sk.dist, (player.x - m.x) * m.skAimX + (player.z - m.z) * m.skAimZ));
      var cx = m.x + m.skAimX * tproj, cz = m.z + m.skAimZ * tproj;
      var perp = Math.sqrt((player.x - cx)*(player.x - cx) + (player.z - cz)*(player.z - cz));
      if (tproj > 0.2 && perp <= 1.35) hurtPlayer(sk.dmg, cx, cz);
      m.x = Math.max(-3.2, Math.min(3.2, m.x + m.skAimX * sk.dist)); m.z = Math.max(-30.5, Math.min(1.5, m.z + m.skAimZ * sk.dist));
    }
    m.root.position.x = m.x; m.root.position.z = m.z;
  }
  function monBurnHurt(dmg, sx, sz){ if (pstat.dead) return; var iv = pstat.inv; pstat.inv = 0; hurtPlayer(dmg, sx, sz); if (pstat.inv > 0.3) pstat.inv = 0.3; }
  function updateMonProjs(dt){
    for (var i = monProjs.length - 1; i >= 0; i--){
      var p = monProjs[i]; p.t += dt; var u = Math.min(1, p.t / p.dur);
      p.mesh.position.set(p.sx + (p.tx - p.sx) * u, 1.2 + Math.sin(u * Math.PI) * 1.7, p.sz + (p.tz - p.sz) * u);
      p.mesh.rotation.x += dt * 9; p.mesh.rotation.z += dt * 7;
      if (u >= 1){
        scene.remove(p.mesh); p.mesh.geometry.dispose(); p.mesh.material.dispose();
        var d = Math.sqrt((player.x - p.tx)*(player.x - p.tx) + (player.z - p.tz)*(player.z - p.tz));
        if (d <= 1.35) hurtPlayer(p.dmg, p.tx, p.tz);
        monProjs.splice(i, 1);
      }
    }
  }
  function updateMonBurns(dt){
    for (var i = monBurns.length - 1; i >= 0; i--){
      var b = monBurns[i]; b.t += dt;
      if (b.t >= b.next && b.ticks > 0){ monBurnHurt(b.dmg, b.sx, b.sz); b.ticks--; b.next += b.every; }
      if (b.ticks <= 0) monBurns.splice(i, 1);
    }
  }
  function updateMonsters(dt, t){
    if (!World.isRain()) return;
    updateMonProjs(dt); updateMonBurns(dt);
    for (var i=0;i<monsters.length;i++){
      var m = monsters[i]; if (m.removed) continue;
      if (m.dead){ m.t += dt;
        if (m.tele) monTeleRemove(m);
        if (m.t > 1.15){ m.removed = true; scene.remove(m.root); continue; }
        MonKit.animate(m.rig, dt, { state:'die', t:m.t, phase:0, seed:m.seed }, t); continue; }
      if (m.frozen > 0){
        m.kx = 0; m.kz = 0;
        if (m.state === 'pre'){ m.state = 'chase'; m.skT = 0; monTeleRemove(m); }
        MonKit.animate(m.rig, dt, { state:'hit', t:0.1, phase:m.phase, seed:m.seed }, t);
        continue;
      }
      var dx = player.x - m.x, dz = player.z - m.z, dist = Math.sqrt(dx*dx + dz*dz) || 0.001;
      if (m.skCD > 0) m.skCD -= dt;
      if (m.kx || m.kz){ m.x += m.kx*dt; m.z += m.kz*dt; m.kx *= Math.exp(-9*dt); m.kz *= Math.exp(-9*dt);
        if (Math.abs(m.kx) < 0.05) m.kx = 0; if (Math.abs(m.kz) < 0.05) m.kz = 0; }
      if (m.state === 'pre'){
        m.skT += dt;
        var dy0 = m.skAimYaw - m.yaw; while (dy0 > Math.PI) dy0 -= Math.PI*2; while (dy0 < -Math.PI) dy0 += Math.PI*2;
        m.yaw += dy0 * Math.min(1, dt*10);
        if (m.skT >= m.sk.pre){
          resolveMonSkill(m, dx, dz, dist);
          monTeleRemove(m); m.state = 'chase'; m.skT = 0; m.skCD = m.sk.cd; m.cd = Math.max(m.cd, 0.5);
        } else {
          m.root.position.x = m.x; m.root.position.z = m.z; m.root.rotation.y = m.yaw;
          MonKit.animate(m.rig, dt, { state:'pre', kind:m.kind, t:m.skT / m.sk.pre, phase:m.phase, seed:m.seed }, t);
          continue;
        }
      } else if (m.state === 'hit'){ m.t -= dt; if (m.t <= 0) m.state = dist < m.aggro ? 'chase' : 'idle'; }
      else if (m.state === 'attack'){
        m.atkPhase += dt / 0.78; m.t += dt;
        if (!m.struck && m.atkPhase >= 0.46){ m.struck = true;
          var d2 = Math.sqrt((player.x - m.x)*(player.x - m.x) + (player.z - m.z)*(player.z - m.z));
          if (d2 < m.range + 0.55) hurtPlayer(m.dmg, m.x, m.z); }
        if (m.atkPhase >= 1){ m.state = 'chase'; m.cd = 1.15 + Math.random()*0.6; }
      } else {
        if (m.cd > 0) m.cd -= dt;
        if (!pstat.dead && dist < m.aggro){
          if (m.sk && m.skCD <= 0 && m.cd <= 0.35 && monSkillReady(m.sk, dist)){
            startMonSkill(m, dx, dz, dist);
            m.root.rotation.y = m.yaw;
            MonKit.animate(m.rig, dt, { state:'pre', kind:m.kind, t:0, phase:m.phase, seed:m.seed }, t);
            continue;
          }
          if (dist < m.range && m.cd <= 0){ m.state = 'attack'; m.atkPhase = 0; m.struck = false; Snd.swing(); }
          else { m.state = 'chase';
            if (dist > m.range * 0.8){ var sp = m.speed * dt; m.x += dx/dist*sp; m.z += dz/dist*sp; m.phase += dt * (0.9 + m.speed*0.42); } }
        } else { m.state = 'idle';
          var hx = m.hx - m.x, hz = m.hz - m.z, hd = Math.sqrt(hx*hx + hz*hz);
          if (hd > 0.3){ m.x += hx/hd*m.speed*0.4*dt; m.z += hz/hd*m.speed*0.4*dt; m.phase += dt*0.7; } }
      }
      m.x = Math.max(-3.2, Math.min(3.2, m.x)); m.z = Math.max(-30.5, Math.min(1.5, m.z));
      var wy = (m.state === 'chase' || m.state === 'attack' || m.state === 'hit') ? Math.atan2(dx, dz) : Math.PI;
      var dy = wy - m.yaw; while (dy > Math.PI) dy -= Math.PI*2; while (dy < -Math.PI) dy += Math.PI*2;
      m.yaw += dy * Math.min(1, dt*6);
      m.root.position.x = m.x; m.root.position.z = m.z; m.root.rotation.y = m.yaw;
      MonKit.animate(m.rig, dt, { state:m.state, t:m.t, atkPhase:Math.min(1, m.atkPhase), phase:m.phase, speed:m.state === 'chase' ? m.speed : 0, seed:m.seed }, t);
    }
  }
'''
s = s[:i0] + NEW_AI + s[i1:]

# 5) MonKit.animateRig：加 pre（前摇）姿态 + 纸鸢收翼 + 灯笼魅增亮 + 眼发光
rep("      if (md === 'idle'){",
    """      if (md === 'pre'){
        var pk = st.kind || '';
        if (pk === 'xiao'){ T.bodyRX = 0.30; T.bodyY = -0.08; T.armLX = 0.55; T.armRX = 0.55; T.legLX = -0.35; T.legRX = 0.35; }
        else if (pk === 'san'){ T.armRX = -2.5; T.foreR = -0.4; T.bodyRX = -0.08; }
        else if (pk === 'shi'){ T.armLX = -2.6; T.armRX = -2.6; T.bodyRX = -0.18; T.bodyY = 0.04; }
        else if (pk === 'deng'){ T.bodyRX = -0.10; T.bodyY = 0.05; T.armLX = -0.6; T.armRX = -0.6; }
        else if (pk === 'kite'){ T.bodyRX = 0.35; T.bodyY = 0.14; T.armLX = 0.6; T.armRX = 0.6; }
        else { T.bodyRX = 0.15; }
      } else if (md === 'idle'){""")
rep("      if (rig.wings){ var fl = Math.sin(t*9.5) * (md === 'chase' ? 0.55 : 0.28); rig.wings[0].rotation.z = -fl; rig.wings[1].rotation.z = fl; }",
    "      if (rig.wings){ if (md === 'pre' && st.kind === 'kite'){ rig.wings[0].rotation.z = -1.15; rig.wings[1].rotation.z = 1.15; } else { var fl = Math.sin(t*9.5) * (md === 'chase' ? 0.55 : 0.28); rig.wings[0].rotation.z = -fl; rig.wings[1].rotation.z = fl; } }")
rep("      if (rig.lamp && md !== 'die') rig.lamp.material.emissiveIntensity = (md === 'chase' ? 2.4 : 1.5) + Math.sin(t*5.5 + seed) * 0.35;",
    "      if (rig.lamp && md !== 'die') rig.lamp.material.emissiveIntensity = (md === 'pre' ? 3.2 : md === 'chase' ? 2.4 : 1.5) + Math.sin(t*5.5 + seed) * 0.35;")
rep("      var glow = md === 'chase' ? 1.8 + Math.sin(t*8)*0.5 : md === 'attack' ? 3.0 : md === 'hit' ? 0.6 : 1.4 + Math.sin(t*2 + seed)*0.3;",
    "      var glow = md === 'chase' ? 1.8 + Math.sin(t*8)*0.5 : md === 'attack' ? 3.0 : md === 'pre' ? 2.8 : md === 'hit' ? 0.6 : 1.4 + Math.sin(t*2 + seed)*0.3;")

# 6) Life：丧尸状态字段 + 倒地/复起/镇住态 动画 + 受伤接口
rep("        live[key].push({ k:it[0], rig:rig, x:it[1], z:it[2], y:it[4] == null ? null : it[4], ph:i * 1.9, sp:0.5 + (i % 3) * 0.14, r:r, yaw:rig.root.rotation.y });",
    "        live[key].push({ k:it[0], rig:rig, x:it[1], z:it[2], y:it[4] == null ? null : it[4], ph:i * 1.9, sp:0.5 + (i % 3) * 0.14, r:r, yaw:rig.root.rotation.y, st: it[0] === 'zombie' ? 'walk' : '', zt:0, downKind:'' });")

rep("""    function anim(o, dt, t){
      var r = o.rig, s = Math.sin(t * 1.3 + o.ph), t2 = t * o.sp * 0.6 + o.ph;""",
    """    // v3.4 丧尸：倒地 → 3s 后撑地复起；倒地时被定身符/星火打中 → 镇住不再起
    function zombiePose(o, dt){
      var r = o.rig; o.zt = (o.zt || 0) + dt;
      if (o.st === 'down'){
        var fall = Math.min(1, o.zt / 0.22);
        r.root.rotation.x = -1.42 * fall; r.root.position.y = 0.20 * fall;
        r.armL.rotation.x = -0.6; r.armR.rotation.x = -2.1; r.legL.rotation.x = 0.25 * fall; r.legR.rotation.x = -0.15 * fall;
        if (o.zt >= 3.0){ o.st = 'rise'; o.zt = 0; }
      } else if (o.st === 'rise'){
        var u = Math.min(1, o.zt / 0.7);
        r.root.rotation.x = -1.42 * (1 - u); r.root.position.y = 0.20 * (1 - u);
        r.armL.rotation.x = -1.45 - 1.1 * Math.sin(u * Math.PI); r.armR.rotation.x = -1.35 - 1.1 * Math.sin(u * Math.PI);
        r.head.rotation.z = 0.22;
        if (o.zt >= 0.7){ o.st = 'walk'; o.zt = 0; r.root.rotation.x = 0; r.root.position.y = 0; r.armL.rotation.x = -1.45; r.armR.rotation.x = -1.35; r.legL.rotation.x = 0; r.legR.rotation.x = 0; }
      } else if (o.st === 'stopped'){
        r.root.rotation.x = -1.42; r.root.position.y = 0.20;
        r.armL.rotation.x = -2.2; r.armR.rotation.x = -2.2; r.head.rotation.z = 0.55; r.legL.rotation.x = 0.2; r.legR.rotation.x = -0.1;
      }
    }
    function hurtZombie(o, kind){
      if (!o || o.k !== 'zombie') return false;
      if (o.st === 'walk' || o.st === 'rise'){ o.st = 'down'; o.zt = 0; o.downKind = kind || 'hit'; return true; }
      if (o.st === 'down'){ if (kind === 'seal' || kind === 'star'){ o.st = 'stopped'; o.zt = 0; return true; } o.zt = 0; return false; }
      return false;
    }
    function anim(o, dt, t){
      if (o.k === 'zombie' && o.st && o.st !== 'walk'){ zombiePose(o, dt); return; }
      var r = o.rig, s = Math.sin(t * 1.3 + o.ph), t2 = t * o.sp * 0.6 + o.ph;""")

rep("    return { update: update, _vis: function(){ return curKey; }, _spawn: spawn, list: function(){ return ORDER.map(function(k){ return { key:k, n: live[k].length }; }); },\n             count: function(){",
    "    return { update: update, _vis: function(){ return curKey; }, _spawn: spawn, list: function(){ return ORDER.map(function(k){ return { key:k, n: live[k].length }; }); },\n             zombies: function(curIdx){ var key = ORDER[curIdx == null ? 0 : curIdx] || ORDER[0]; buildGroup(key); return live[key]; }, hurtZ: hurtZombie,\n             count: function(){")

# 7) 主角连斩也能砍倒丧尸
rep("""      if (d < 2.2 && (dx*fx2 + dz*fz2)/d > 0.3){
        hurtMon(m, dmg, dx/d*4.2, dz/d*4.2);
        break;
      }
    }
  }""",
    """      if (d < 2.2 && (dx*fx2 + dz*fz2)/d > 0.3){
        hurtMon(m, dmg, dx/d*4.2, dz/d*4.2);
        break;
      }
    }
    if (World.isRain() && Life && Life.zombies){
      var zs = Life.zombies(World.cur());
      for (var zi = 0; zi < zs.length; zi++){
        var z = zs[zi]; if (z.k !== 'zombie' || z.st === 'stopped') continue;
        var zdx = z.x - player.x, zdz = z.z - player.z, zd = Math.sqrt(zdx*zdx + zdz*zdz) || 0.001;
        if (zd < 2.3 && (zdx*fx2 + zdz*fz2)/zd > 0.2){
          if (Life.hurtZ(z, 'hit')){ Snd.hit(); if (z.st === 'down') setBubble('丧尸倒地——<b>三息便起</b>；定身符或星火能按住它。', 2400); }
          break;
        }
      }
    }
  }""")

# 8) 星火命中丧尸（火 → 倒地时阻止复起）
rep("""        if (!gone){
          for (var j=0;j<monsters.length;j++){ var m = monsters[j]; if (m.dead || m.removed) continue;
            var ddx = m.x - p.x, ddz = m.z - p.z;
            if (Math.sqrt(ddx*ddx + ddz*ddz) < 0.60){ hurtMon(m, 8 * (window.__roleAtk || 1), p.dx*4.5, p.dz*4.5); gone = true; break; } }
        }""",
    """        if (!gone){
          for (var j=0;j<monsters.length;j++){ var m = monsters[j]; if (m.dead || m.removed) continue;
            var ddx = m.x - p.x, ddz = m.z - p.z;
            if (Math.sqrt(ddx*ddx + ddz*ddz) < 0.60){ hurtMon(m, 8 * (window.__roleAtk || 1), p.dx*4.5, p.dz*4.5); gone = true; break; } }
          if (!gone && World.isRain() && Life && Life.zombies){
            var zs2 = Life.zombies(World.cur());
            for (var zj=0; zj<zs2.length; zj++){
              var zz = zs2[zj]; if (zz.k !== 'zombie' || zz.st === 'stopped') continue;
              var zdx2 = zz.x - p.x, zdz2 = zz.z - p.z;
              if (Math.sqrt(zdx2*zdx2 + zdz2*zdz2) < 0.85){ Life.hurtZ(zz, 'star'); Snd.hit(); gone = true; break; }
            }
          }
        }""")

# 9) 定身符：没有雨隘怪时，可镇住倒地丧尸
rep("        if (!best){ setBubble('六步之内没有妖，<b>符先捏在手里</b>。', 1800); return false; }",
    """        var zb = null, zbd = 6.0;
        if (World.isRain() && Life && Life.zombies){ var zs3 = Life.zombies(World.cur()); for (var zi3=0; zi3<zs3.length; zi3++){ var z3 = zs3[zi3]; if (z3.k !== 'zombie' || z3.st === 'stopped') continue; var zdx3 = z3.x - player.x, zdz3 = z3.z - player.z, zd3 = Math.sqrt(zdx3*zdx3 + zdz3*zdz3); if (zd3 < zbd){ zbd = zd3; zb = z3; } } }
        if (!best && zb){ st.seal = defs.seal.cd; Life.hurtZ(zb, 'seal');
          var zring = new THREE.Mesh(new THREE.TorusGeometry(0.62, 0.045, 8, 28), new THREE.MeshBasicMaterial({ color:0xffd45a, transparent:true, opacity:0.92 })); zring.rotation.x = Math.PI/2; zring.position.set(zb.x, 0.08, zb.z); scene.add(zring); zb.ring = zring;
          pstat.castKind = 'seal'; pstat.castT = 0; pstat.castDur = 0.25; pstat.atkT = -1; Snd.sealSfx();
          setBubble('定身符镇住倒地的丧尸——<b>它起不来了</b>。', 1800); return true; }
        if (!best){ setBubble('六步之内没有妖，<b>符先捏在手里</b>。', 1800); return false; }""")

# 10) 自测钩子
rep("pstat:pstat, monsters:monsters, MON_TOTAL:MON_TOTAL, Snd:Snd, MonKit:MonKit, pr:__pr, attack:function(){ tryAttack(); }, hurt:function(d){ hurtPlayer(d, player.x + 1, player.z); } };",
    "pstat:pstat, monsters:monsters, MON_TOTAL:MON_TOTAL, Snd:Snd, MonKit:MonKit, pr:__pr, attack:function(){ tryAttack(); }, hurt:function(d){ hurtPlayer(d, player.x + 1, player.z); }, strike:function(){ atkStrike(); }, monUpdate:function(dt, t){ updateMonsters(dt, t); }, monProjs:function(){ return monProjs; }, monBurns:function(){ return monBurns; } };")

io.open(D + '万象世界_v34.html', 'w', encoding='utf-8').write(s)
io.open(D + '万象世界.html', 'w', encoding='utf-8').write(s)
print('BUILD_V34_OK', len(s))