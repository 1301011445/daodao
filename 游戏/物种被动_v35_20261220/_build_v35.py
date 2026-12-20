# -*- coding: utf-8 -*-
# v3.5 物种被动 v1.5：精灵治愈光环 / 魔法师护盾 / 仙人赐福 / 龙吐息 / 鹿兔受惊逃跑
# （01_技能设置规划 第三节；丧尸·再生已在 v3.4 实装）
# 读 v34 写 v35
import io

D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
s = io.open(D + '万象世界_v34.html', encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, ('count', s.count(a), a[:120])
    s = s.replace(a, b)


# 0) 标题
rep('<title>道 · 万象世界 v3.4（动作技能 v1.4 · 雨隘五怪前摇技能 · 丧尸倒地复起 · 怪物精模 · 雨魈/伞魅/石敢当/灯笼魅/纸鸢煞 · 12 场景',
    '<title>道 · 万象世界 v3.5（物种被动 v1.5 · 精灵治愈光环 · 魔法师护盾 · 仙人赐福 · 龙吐息 · 鹿兔受惊 · 动作技能 v1.4 · 12 场景')

# 1) pstat 加护盾/赐福字段
rep("  var pstat = { hp:100, max:100, inv:0, atkT:-1, kills:0, dead:false, regenT:0,",
    "  var pstat = { hp:100, max:100, inv:0, atkT:-1, kills:0, dead:false, regenT:0, shieldT:0, bless:0,")

# 2) hurtPlayer：淡紫护盾挡下一击（挡下即碎，2 秒内有效）
rep("""  function hurtPlayer(dmg, sx0, sz0){
    if (pstat.inv > 0 || pstat.dead) return;
    var __dm = dmg * (window.__roleDef || 1);""",
    """  function hurtPlayer(dmg, sx0, sz0){
    if (pstat.dead) return;
    if (pstat.shieldT > 0){ pstat.shieldT = 0; if (typeof Life !== 'undefined' && Life && Life.shieldBreak) Life.shieldBreak(); return; }
    if (pstat.inv > 0) return;
    var __dm = dmg * (window.__roleDef || 1);""")

# 3) 物种实例加 pv（被动状态）
rep("      speed:c.speed, dmg:c.dmg, range:c.range, aggro:c.aggro, seed:d[3], dead:false, removed:false, kx:0, kz:0, sk:rig.sk || null, skCD:1.4 + Math.random()*1.6, skT:0, skAimX:0, skAimZ:0, skAimYaw:0, skTX:0, skTZ:0, tele:null });",
    "      speed:c.speed, dmg:c.dmg, range:c.range, aggro:c.aggro, seed:d[3], dead:false, removed:false, kx:0, kz:0, sk:rig.sk || null, skCD:1.4 + Math.random()*1.6, skT:0, skAimX:0, skAimZ:0, skAimYaw:0, skTX:0, skTZ:0, tele:null });")

# 4) Life 实例加 pv
rep("live[key].push({ k:it[0], rig:rig, x:it[1], z:it[2], y:it[4] == null ? null : it[4], ph:i * 1.9, sp:0.5 + (i % 3) * 0.14, r:r, yaw:rig.root.rotation.y, st: it[0] === 'zombie' ? 'walk' : '', zt:0, downKind:'' });",
    "live[key].push({ k:it[0], rig:rig, x:it[1], z:it[2], y:it[4] == null ? null : it[4], ph:i * 1.9, sp:0.5 + (i % 3) * 0.14, r:r, yaw:rig.root.rotation.y, st: it[0] === 'zombie' ? 'walk' : '', zt:0, downKind:'', pv:null });")

# 5) 物种被动主体（插在 spawn 清单之后、zombiePose 之前）
PASSIVE = r'''
    // ==================== v3.5 物种被动 v1.5（01_技能设置规划 第三节）====================
    // 精灵·治愈光环 / 魔法师·护盾 / 仙人·赐福 / 龙·吐息 / 鹿兔·受惊逃跑；丧尸·再生见 v3.4 zombiePose/hurtZombie
    var PV = {
      elf:      { healR:3.0, healPer:1.0 },
      mage:     { shieldR:5.0, shieldDur:2.0, shieldCD:20.0 },
      immortal: { blessR:2.0, blessRearm:2.6 },
      dragon:   { breathCD:6.0, breathDur:1.6 },
      deer:     { fleeR:2.5, fleeDist:3.0, returnAt:3.0, fleeSpd:5.0, backSpd:3.2, rearmR:3.2 },
      rabbit:   { fleeR:2.5, fleeDist:3.0, returnAt:3.0, fleeSpd:5.0, backSpd:3.2, rearmR:3.2 }
    };
    var fxParticles = [];          // 龙吐息火粒 / 仙人光点（挂 scene，短命自清）
    var shieldMesh = null, shieldBreakT = 0;
    function rnd2(a, b){ return a + Math.random() * (b - a); }
    function shieldEnsure(){
      if (shieldMesh) return shieldMesh;
      var mat = new G.MeshBasicMaterial({ color:0xc9b0ff, transparent:true, opacity:0.30, side:G.DoubleSide, depthWrite:false });
      shieldMesh = new G.Mesh(new G.SphereGeometry(0.84, 20, 14), mat);
      shieldMesh.visible = false; shieldMesh.renderOrder = 5;
      scene.add(shieldMesh);
      return shieldMesh;
    }
    function initPv(o){
      var k = o.k;
      if (k === 'elf'){
        var rm = new G.MeshBasicMaterial({ color:0x7fefd6, transparent:true, opacity:0.24, side:G.DoubleSide, depthWrite:false });
        var ring = new G.Mesh(new G.RingGeometry(0.58, 0.88, 40), rm);
        ring.rotation.x = -Math.PI / 2; ring.position.y = 0.035; ring.renderOrder = 3;
        o.rig.root.add(ring);
        return { ring:ring, on:0, acc:0 };
      }
      if (k === 'mage') return { cd:0, flash:0, casts:0 };
      if (k === 'immortal') return { armed:true, n:0, rearmR:PV.immortal.blessRearm };
      if (k === 'dragon') return { cd:1.2 + ((o.ph * 7) % 2.4), breathing:false, bt:0, em:0, breaths:0 };
      if (k === 'deer' || k === 'rabbit') return { st:'calm', t:0, armed:true, tx:0, tz:0, sx:0, sz:0, rc:0 };
      return null;
    }
    function makeFlame(x, y, z, dx, dy, dz, hot){
      var c = hot ? 0xffe066 : (Math.random() < 0.5 ? 0xff9a3c : 0xff6a26);
      var m = new G.MeshBasicMaterial({ color:c, transparent:true, opacity:0.92, depthWrite:false });
      var me = new G.Mesh(new G.SphereGeometry(0.19 + Math.random() * 0.13, 10, 8), m);
      me.position.set(x, y, z); me.renderOrder = 4; scene.add(me);
      fxParticles.push({ mesh:me, kind:'flame', vx:dx, vy:dy, vz:dz, t:0, life:0.60 + Math.random() * 0.30 });
    }
    var moteGlowTex = null;
    function glowTex(){
      if (moteGlowTex) return moteGlowTex;
      var cv = document.createElement('canvas'); cv.width = cv.height = 128;
      var cx = cv.getContext('2d');
      var gr = cx.createRadialGradient(64, 64, 0, 64, 64, 64);
      gr.addColorStop(0, 'rgba(255,252,230,1)');
      gr.addColorStop(0.25, 'rgba(255,244,190,0.75)');
      gr.addColorStop(0.55, 'rgba(255,226,140,0.28)');
      gr.addColorStop(1, 'rgba(255,220,120,0)');
      cx.fillStyle = gr; cx.fillRect(0, 0, 128, 128);
      moteGlowTex = new G.CanvasTexture(cv); return moteGlowTex;
    }
    function makeMote(x, z){
      var m = new G.MeshBasicMaterial({ color:0xfffbe6, transparent:true, opacity:0.95, depthWrite:false, blending:G.AdditiveBlending });
      var me = new G.Mesh(new G.SphereGeometry(0.095, 10, 8), m);
      me.position.set(x, 1.7, z); me.renderOrder = 6; scene.add(me);
      var halo = new G.Sprite(new G.SpriteMaterial({ map: glowTex(), color:0xfff2b8, transparent:true, opacity:0.9, depthWrite:false, blending:G.AdditiveBlending }));
      halo.scale.set(0.80, 0.80, 1); halo.renderOrder = 6; me.add(halo);
      fxParticles.push({ mesh:me, kind:'mote', x:x, z:z, y0:1.7, t:0, life:1.5 });
    }
    function dropFx(i){
      var p = fxParticles[i]; scene.remove(p.mesh); p.mesh.geometry.dispose(); p.mesh.material.dispose(); fxParticles.splice(i, 1);
    }
    function stepParticles(dt){
      for (var i = fxParticles.length - 1; i >= 0; i--){
        var p = fxParticles[i]; p.t += dt;
        var u = Math.min(1, p.t / p.life);
        if (p.kind === 'flame'){
          p.mesh.position.x += p.vx * dt; p.mesh.position.y += p.vy * dt; p.mesh.position.z += p.vz * dt;
          p.vy += 0.9 * dt;
          var sc = 1 + u * 1.4; p.mesh.scale.set(sc, sc, sc);
          p.mesh.material.opacity = 0.92 * (1 - u);
        } else {
          var fall = u < 0.72 ? (u / 0.72) : 1;
          var ease = fall * fall * (3 - 2 * fall);
          p.mesh.position.y = p.y0 + (0.34 - p.y0) * ease;
          p.mesh.position.x = p.x + Math.sin(p.t * 2.2) * 0.05 * (1 - fall);
          p.mesh.position.z = p.z + Math.cos(p.t * 1.9) * 0.05 * (1 - fall);
          var ps = 1 + 0.28 * Math.sin(p.t * 12); p.mesh.scale.set(ps, ps, ps);
          p.mesh.material.opacity = u < 0.72 ? 0.95 : 0.95 * (1 - (u - 0.72) / 0.28);
        }
        if (u >= 1) dropFx(i);
      }
    }
    function clearPassiveFx(){
      for (var i = fxParticles.length - 1; i >= 0; i--) dropFx(i);
      if (shieldMesh) shieldMesh.visible = false;
      if (pstat) pstat.shieldT = 0;
    }
    function clampToZone(x, z, curIdx){
      var info = null; try { info = World.info(curIdx); } catch (e){}
      if (info && info.bound){ var b = info.bound; x = Math.max(b.x0 + 0.8, Math.min(b.x1 - 0.8, x)); z = Math.max(b.z0 + 0.8, Math.min(b.z1 - 0.8, z)); }
      return [x, z];
    }
    function passiveWorld(dt, t){
      if (shieldBreakT > 0) shieldBreakT = Math.max(0, shieldBreakT - dt);
      if (pstat.shieldT > 0){
        pstat.shieldT = Math.max(0, pstat.shieldT - dt);
        var sm = shieldEnsure(); sm.visible = true;
        sm.position.set(player.x, 0.98 + (player.jy || 0), player.z);
        var ss = 1 + Math.sin(t * 6.5) * 0.035; sm.scale.set(ss, ss, ss);
        sm.material.opacity = 0.30 + 0.10 * Math.sin(t * 5.0) + (pstat.shieldT < 0.35 ? (0.35 - pstat.shieldT) * 0.9 : 0);
      } else if (shieldMesh && shieldMesh.visible){ shieldMesh.visible = false; }
      stepParticles(dt);
    }
    function passiveUpdate(o, dt, t, curIdx){
      if (!o.pv){ o.pv = initPv(o); if (!o.pv) return; }
      var pv = o.pv, k = o.k, rp = o.rig.root.position;
      var dx = rp.x - player.x, dz = rp.z - player.z, dist = Math.sqrt(dx * dx + dz * dz);
      if (k === 'elf'){
        // 治愈光环：3m 内每秒 +1 HP（脚下淡青圈随治疗变亮）
        var on = dist <= PV.elf.healR && !pstat.dead;
        pv.on += ((on ? 1 : 0) - pv.on) * Math.min(1, dt * 6);
        pv.ring.material.opacity = 0.24 + 0.60 * pv.on + Math.sin(t * 5.2 + o.ph) * 0.08 * pv.on;
        var rsc = 1 + 0.06 * pv.on * Math.sin(t * 3.4 + o.ph); pv.ring.scale.set(rsc, rsc, rsc);
        if (on && pstat.hp < pstat.max){
          pstat.hp = Math.min(pstat.max, pstat.hp + PV.elf.healPer * dt);
          if (hpChipEl) hpChipEl.textContent = '气血 ' + Math.round(pstat.hp);
          pv.acc += dt;
        }
      } else if (k === 'mage'){
        // 护盾：5m 内给玩家套 2s 淡紫罩（每 20s 一次）
        if (pv.cd > 0) pv.cd = Math.max(0, pv.cd - dt);
        if (pv.flash > 0) pv.flash = Math.max(0, pv.flash - dt);
        if (pv.cd <= 0 && pstat.shieldT <= 0 && !pstat.dead && dist <= PV.mage.shieldR){
          pstat.shieldT = PV.mage.shieldDur; pv.cd = PV.mage.shieldCD; pv.flash = 0.8; pv.casts++;
          setBubble('魔法师为你撑起<b>淡紫护盾</b>——2 秒内挡下一击。', 2400);
        }
      } else if (k === 'immortal'){
        // 赐福：玩家靠近 2m 落一枚小光点（+1 计数）；离开 2.6m 后可再次触发
        if (dist <= PV.immortal.blessR && pv.armed && !pstat.dead){
          pv.armed = false; pv.n++; pstat.bless = (pstat.bless || 0) + 1;
          var ang = pstat.bless * 2.1 + o.ph;
          var cl = clampToZone(player.x + Math.cos(ang) * 0.55, player.z + Math.sin(ang) * 0.55, curIdx);
          makeMote(cl[0], cl[1]);
          setBubble('仙人赐福——小光点落在你脚边（第 ' + pstat.bless + ' 枚）', 2400);
        } else if (!pv.armed && dist > pv.rearmR){ pv.armed = true; }
      } else if (k === 'dragon'){
        // 吐息：每 6s 从龙口喷 1.6s 火焰，表演性，不伤玩家
        if (pv.cd > 0) pv.cd = Math.max(0, pv.cd - dt);
        if (!pv.breathing && pv.cd <= 0){ pv.breathing = true; pv.bt = PV.dragon.breathDur; pv.em = 0; pv.breaths++; }
        if (pv.breathing){
          pv.bt -= dt; pv.em += dt;
          var rr = o.rig.root, yaw = rr.rotation.y, fdx = Math.sin(yaw), fdz = Math.cos(yaw);
          var hx = rr.position.x + fdx * 0.58, hz = rr.position.z + fdz * 0.58;
          var hy = o.rig.segs[0].position.y + 0.05;
          while (pv.em >= 0.035){
            pv.em -= 0.035;
            makeFlame(hx + rnd2(-0.06, 0.06), hy + rnd2(-0.06, 0.06), hz + rnd2(-0.06, 0.06),
              fdx * 5.0 + rnd2(-0.7, 0.7), -0.55 + rnd2(-0.25, 0.25), fdz * 5.0 + rnd2(-0.7, 0.7), Math.random() < 0.35);
          }
          if (pv.bt <= 0){ pv.breathing = false; pv.cd = PV.dragon.breathCD; }
        }
      } else if (k === 'deer' || k === 'rabbit'){
        // 受惊逃跑：2.5m 内转身跑开 3m，3s 回位
        var cfg = PV[k];
        if (pv.st === 'calm'){
          if (!pv.armed && dist > cfg.rearmR) pv.armed = true;
          if (pv.armed && dist <= cfg.fleeR && !pstat.dead){
            var ux, uz;
            if (dist > 0.05){ ux = dx / dist; uz = dz / dist; } else { ux = Math.cos(o.ph); uz = Math.sin(o.ph); }
            var cl2 = clampToZone(rp.x + ux * cfg.fleeDist, rp.z + uz * cfg.fleeDist, curIdx);
            pv.sx = rp.x; pv.sz = rp.z; pv.tx = cl2[0]; pv.tz = cl2[1]; pv.st = 'flee'; pv.t = 0; pv.armed = false;
          }
        }
      }
    }
    function fleeAnim(o, dt, t){
      var pv = o.pv, cfg = PV[o.k], r = o.rig, rp = r.root.position;
      pv.t += dt;
      var moved = false;
      if (pv.st === 'flee'){
        var ddx = pv.tx - rp.x, ddz = pv.tz - rp.z, d = Math.sqrt(ddx * ddx + ddz * ddz);
        if (d > 0.06){
          var step = Math.min(d, cfg.fleeSpd * dt);
          rp.x += ddx / d * step; rp.z += ddz / d * step; r.root.rotation.y = Math.atan2(ddx, ddz); moved = true;
        } else { pv.st = 'wait'; }
        if (pv.t >= 1.2) pv.st = 'wait';
      } else if (pv.st === 'wait'){
        if (pv.t >= cfg.returnAt) pv.st = 'back';
      }
      if (pv.st === 'back'){
        var t2 = t * o.sp * 0.6 + o.ph;
        var nx = o.x + Math.cos(t2) * o.r, nz = o.z + Math.sin(t2 * 0.8) * o.r;
        var ddx2 = nx - rp.x, ddz2 = nz - rp.z, d2 = Math.sqrt(ddx2 * ddx2 + ddz2 * ddz2);
        if (d2 > 0.12){
          var step2 = Math.min(d2, cfg.backSpd * dt);
          rp.x += ddx2 / d2 * step2; rp.z += ddz2 / d2 * step2; r.root.rotation.y = Math.atan2(ddx2, ddz2); moved = true;
        } else { pv.st = 'calm'; pv.t = 0; rp.y = 0; }
      }
      if (o.k === 'deer'){
        var w = Math.sin(t * (moved ? 11 : 2.5) + o.ph) * (moved ? 0.62 : 0.06);
        for (var i = 0; i < 4; i++) r.legs[i].rotation.x = (i === 0 || i === 3 ? w : -w);
        r.head.rotation.x = (pv.st === 'wait') ? -0.28 : (moved ? 0.05 : Math.sin(t * 1.1 + o.ph) * 0.12);
        rp.y = moved ? Math.abs(Math.sin(t * 11 + o.ph)) * 0.05 : 0;
      } else {
        rp.y = moved ? Math.abs(Math.sin(t * 11 + o.ph)) * 0.16 : Math.abs(Math.sin(t * 5 + o.ph)) * 0.03;
        r.head.rotation.x = (pv.st === 'wait') ? -0.22 : 0;
      }
    }
'''
rep("    spawn('exotic',   [ ['mage', -4, -8], ['immortal', 4, -12, 1.5, 2.2], ['dragon', -2, -18, 3.0, 5.5] ]);\n",
    "    spawn('exotic',   [ ['mage', -4, -8], ['immortal', 4, -12, 1.5, 2.2], ['dragon', -2, -18, 3.0, 5.5] ]);\n" + PASSIVE)

# 6) anim：鹿兔受惊态走 fleeAnim；魔法师/龙的姿态细节
rep("""    function anim(o, dt, t){
      if (o.k === 'zombie' && o.st && o.st !== 'walk'){ zombiePose(o, dt); return; }""",
    """    function anim(o, dt, t){
      if (o.pv && o.pv.st && o.pv.st !== 'calm' && (o.k === 'deer' || o.k === 'rabbit')){ fleeAnim(o, dt, t); return; }
      if (o.k === 'zombie' && o.st && o.st !== 'walk'){ zombiePose(o, dt); return; }""")
rep("""        r.orb.material.emissiveIntensity = 1.3 + Math.sin(t * 3.1 + o.ph) * 0.6;
        r.armR.rotation.x = -0.15 + s * 0.06; r.head.rotation.y = Math.sin(t * 0.7 + o.ph) * 0.3;""",
    """        var mf = (o.pv && o.pv.flash > 0) ? Math.min(1, o.pv.flash * 2.2) : 0;
        r.orb.material.emissiveIntensity = 1.3 + Math.sin(t * 3.1 + o.ph) * 0.6 + mf * 2.6;
        r.armR.rotation.x = -0.15 + s * 0.06 - mf * 1.15; r.head.rotation.y = Math.sin(t * 0.7 + o.ph) * 0.3;""")
rep("        r.head.rotation.y = Math.sin(t * 1.4 + o.ph) * 0.35;\n      }\n    }\n",
    "        r.head.rotation.y = Math.sin(t * 1.4 + o.ph) * 0.35;\n        r.head.rotation.x = (o.pv && o.pv.breathing) ? -0.18 : 0;\n      }\n    }\n")

# 7) Life.update：每帧被动
rep("""      var arr = live[key]; if (!arr) return;
      // 只有在切到新场景时才按 y 复位（悬浮类下次 anim 会重设）
      for (var i = 0; i < arr.length; i++) anim(arr[i], dt, t);
    }""",
    """      var arr = live[key]; if (!arr) return;
      // 只有在切到新场景时才按 y 复位（悬浮类下次 anim 会重设）
      passiveWorld(dt, t);
      for (var i = 0; i < arr.length; i++){ passiveUpdate(arr[i], dt, t, curIdx == null ? 0 : curIdx); anim(arr[i], dt, t); }
    }""")

# 8) Life 返回对象：自测钩子
rep("""             zombies: function(curIdx){ var key = ORDER[curIdx == null ? 0 : curIdx] || ORDER[0]; buildGroup(key); return live[key]; }, hurtZ: hurtZombie,
             count: function(){""",
    """             zombies: function(curIdx){ var key = ORDER[curIdx == null ? 0 : curIdx] || ORDER[0]; buildGroup(key); return live[key]; }, hurtZ: hurtZombie,
             cfg: PV,
             passives: function(curIdx){ var key = ORDER[curIdx == null ? 0 : curIdx] || ORDER[0]; buildGroup(key); return live[key].filter(function(o){ return o.pv; }).map(function(o){ return { k:o.k, n:(o.pv.n||0), casts:(o.pv.casts||0), breaths:(o.pv.breaths||0), st:(o.pv.st||''), armed:!!o.pv.armed, cd:(o.pv.cd||0), on:(o.pv.on||0), flash:(o.pv.flash||0) }; }); },
             fx: function(){ return fxParticles.map(function(p){ return { kind:p.kind, x:p.mesh.position.x, y:p.mesh.position.y, z:p.mesh.position.z, op:p.mesh.material.opacity, t:p.t, life:p.life }; }); },
             shield: function(){ return { visible: !!(shieldMesh && shieldMesh.visible), x: shieldMesh ? shieldMesh.position.x : 0, y: shieldMesh ? shieldMesh.position.y : 0, z: shieldMesh ? shieldMesh.position.z : 0, opacity: shieldMesh ? shieldMesh.material.opacity : 0, color: shieldMesh ? shieldMesh.material.color.getHexString() : '' }; },
             shieldBreak: function(){ pstat.shieldT = 0; if (shieldMesh) shieldMesh.visible = false; },
             clearFx: clearPassiveFx,
             count: function(){""")

io.open(D + '万象世界_v35.html', 'w', encoding='utf-8').write(s)
io.open(D + '万象世界.html', 'w', encoding='utf-8').write(s)
print('BUILT v35 bytes=%d' % len(s.encode('utf-8')))