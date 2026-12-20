# -*- coding: utf-8 -*-
# v3.6 动作补缺 v1.6：精灵施法抬手 / 魔法师火球投掷 / 仙人御剑前倾 / 鹿低头吃草 / 兔竖耳抖动+三连跳 / 龙摆尾加速
# 读 v35 写 v36；另补 v1.5 边界值：仙人 2.0/2.6m、鹿兔 2.5/3.2m（判据见 _test_v36.py）
import io

D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
s = io.open(D + '万象世界_v35.html', encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, ('count', s.count(a), a[:140])
    s = s.replace(a, b)


# 0) 标题
rep('<title>道 · 万象世界 v3.5（物种被动 v1.5 · 精灵治愈光环 · 魔法师护盾 · 仙人赐福 · 龙吐息 · 鹿兔受惊 · 动作技能 v1.4 · 12 场景',
    '<title>道 · 万象世界 v3.6（动作补缺 v1.6 · 精灵施法抬手 · 魔法师火球投掷 · 仙人御剑前倾 · 鹿低头吃草 · 兔竖耳抖动/三连跳 · 龙摆尾加速 · 物种被动 v1.5 · 动作技能 v1.4 · 12 场景')

# 1) 兔耳返回引用（供竖耳抖动/贴背）
rep("""      return { kind:'rabbit', root:root, head:head };""",
    """      return { kind:'rabbit', root:root, head:head, earL:eL, earR:eR };""")

# 2) PV.act 动作参数表（动作补缺的可调数值，判据直接读）
rep("""      rabbit:   { fleeR:2.5, fleeDist:3.0, returnAt:3.0, fleeSpd:5.0, backSpd:3.2, rearmR:3.2 }
    };""",
    """      rabbit:   { fleeR:2.5, fleeDist:3.0, returnAt:3.0, fleeSpd:5.0, backSpd:3.2, rearmR:3.2 }
    };
    // v3.6 动作补缺参数（01/03 规划；纯表演/氛围，不伤玩家）
    PV.act = {
      elfRaise:      { armX:1.30, sway:0.14, swayHz:4.2 },                 // 精灵·施法抬手（治疗中 pv.on>0 双臂前举）
      mageThrow:     { wind:0.55, swing:0.22, recover:0.40, dur:1.17, fireAt:0.77, cdMin:9.0, cdMax:12.0, windX:1.10, swingX:-1.85, speed:6.5, life:1.1 },  // 魔法师·火球投掷
      immortalDash:  { cd:9.0, dur:1.8, mult:2.2, lean:0.34, trailEvery:0.055, trailLife:0.45 },                     // 仙人·御剑前倾加速
      deerGraze:     { dur:2.8, cdMin:9.5, cdMax:13.5, neckX:2.75, headX:0.68, nibbleHz:6.5 },                       // 鹿·低头吃草（颈角 -0.55→+2.20，Δ=+2.75）
      rabbitJump:    { cycle:0.42, hops:3, hopFrac:0.70, hopH:0.12, twitchZero:0.965, twitchHz:46, twitchAmp:0.34 }, // 兔·三连跳+竖耳抖动
      dragonSurge:   { cd:8.5, dur:2.0, waveSlow:2.0, waveFast:5.6, orbitMult:1.45, tailAmp:1.10, yAmp:0.25 }        // 龙·摆尾加速
    };""")

# 3) initPv：各物种动作状态字段
rep("""      if (k === 'mage') return { cd:0, flash:0, casts:0 };
      if (k === 'immortal') return { armed:true, n:0, rearmR:PV.immortal.blessRearm };
      if (k === 'dragon') return { cd:1.2 + ((o.ph * 7) % 2.4), breathing:false, bt:0, em:0, breaths:0 };
      if (k === 'deer' || k === 'rabbit') return { st:'calm', t:0, armed:true, tx:0, tz:0, sx:0, sz:0, rc:0 };""",
    """      if (k === 'mage') return { cd:0, flash:0, casts:0, thCD:3.0 + ((o.ph * 5.3) % 4.0), thT:0, thFired:0, throws:0 };
      if (k === 'immortal'){ o.rig.root.rotation.order = 'YXZ'; return { armed:true, n:0, rearmR:PV.immortal.blessRearm, dashT:0, dashCD:3.0 + ((o.ph * 4.1) % 4.0), dashes:0, tem:0, orbX:0 }; }
      if (k === 'dragon') return { cd:1.2 + ((o.ph * 7) % 2.4), breathing:false, bt:0, em:0, breaths:0, surgeT:0, surgeCD:4.0 + ((o.ph * 3.3) % 3.0), surges:0, waveX:0, orbX:0 };
      if (k === 'deer') return { st:'calm', t:0, armed:true, tx:0, tz:0, sx:0, sz:0, rc:0, grazeT:0, grazeCD:2.5 + ((o.ph * 3.1) % 4.0), grazes:0 };
      if (k === 'rabbit') return { st:'calm', t:0, armed:true, tx:0, tz:0, sx:0, sz:0, rc:0 };""")

# 4) 新特效：魔法师火球（不伤人） / 仙人光尾
rep("""      fxParticles.push({ mesh:me, kind:'mote', x:x, z:z, y0:1.7, t:0, life:1.5 });
    }""",
    """      fxParticles.push({ mesh:me, kind:'mote', x:x, z:z, y0:1.7, t:0, life:1.5 });
    }
    // v3.6：魔法师表演火球（橙金加色球 + 光晕，抛物线，不伤玩家）
    function makeFireball(x, y, z, vx, vy, vz){
      var m = new G.MeshBasicMaterial({ color:0xff8a1e, transparent:false, depthWrite:false });   // 实色橙金核心（不用加色，避免蓝天底上泛白）
      var me = new G.Mesh(new G.SphereGeometry(0.14, 10, 8), m);
      me.position.set(x, y, z); me.renderOrder = 6; scene.add(me);
      var halo = new G.Sprite(new G.SpriteMaterial({ map: glowTex(), color:0xff7a22, transparent:true, opacity:0.70, depthWrite:false, blending:G.AdditiveBlending }));
      halo.scale.set(0.64, 0.64, 1); halo.renderOrder = 6; me.add(halo);
      fxParticles.push({ mesh:me, kind:'mfire', vx:vx, vy:vy, vz:vz, t:0, life:PV.act.mageThrow.life });
    }
    // v3.6：仙人御剑光尾（原地淡金 Sprite，0.45s 淡出）
    function makeStreak(x, y, z){
      var sp = new G.Sprite(new G.SpriteMaterial({ map: glowTex(), color:0xffe9a8, transparent:true, opacity:0.55, depthWrite:false, blending:G.AdditiveBlending }));
      sp.position.set(x, y, z); sp.scale.set(0.55, 0.55, 1); sp.renderOrder = 5; scene.add(sp);
      fxParticles.push({ mesh:sp, kind:'streak', t:0, life:PV.act.immortalDash.trailLife });
    }""")

# 5) dropFx：Sprite 不触碰共享几何体
rep("""    function dropFx(i){
      var p = fxParticles[i]; scene.remove(p.mesh); p.mesh.geometry.dispose(); p.mesh.material.dispose(); fxParticles.splice(i, 1);
    }""",
    """    function dropFx(i){
      var p = fxParticles[i]; scene.remove(p.mesh); if (!p.mesh.isSprite && p.mesh.geometry) p.mesh.geometry.dispose(); p.mesh.material.dispose(); fxParticles.splice(i, 1);
    }""")

# 6) stepParticles：mfire 抛物 / streak 淡出
rep("""        } else {
          var fall = u < 0.72 ? (u / 0.72) : 1;""",
    """        } else if (p.kind === 'mfire'){
          p.mesh.position.x += p.vx * dt; p.mesh.position.y += p.vy * dt; p.mesh.position.z += p.vz * dt;
          p.vy -= 3.2 * dt;
          var msc = 1 + u * 0.9; p.mesh.scale.set(msc, msc, msc);
          p.mesh.material.opacity = 0.95 * (1 - u * u);
        } else if (p.kind === 'streak'){
          var ssc = 1.0 - u * 0.45; p.mesh.scale.set(ssc, ssc, 1);
          p.mesh.material.opacity = 0.55 * (1 - u);
        } else {
          var fall = u < 0.72 ? (u / 0.72) : 1;""")

# 7a) passiveUpdate · 魔法师：火球投掷计时
rep("""        if (pv.cd > 0) pv.cd = Math.max(0, pv.cd - dt);
        if (pv.flash > 0) pv.flash = Math.max(0, pv.flash - dt);
        if (pv.cd <= 0 && pstat.shieldT <= 0 && !pstat.dead && dist <= PV.mage.shieldR){""",
    """        if (pv.cd > 0) pv.cd = Math.max(0, pv.cd - dt);
        if (pv.flash > 0) pv.flash = Math.max(0, pv.flash - dt);
        // v3.6 火球投掷（表演性）：每 9–12s 蓄势 0.55s → 前挥 0.22s（0.77s 掷出）→ 收势 0.40s
        var MA = PV.act.mageThrow;
        if (pv.thCD > 0) pv.thCD = Math.max(0, pv.thCD - dt);
        if (pv.thT > 0){
          pv.thT += dt;
          if (pv.thT >= MA.fireAt && !pv.thFired){
            pv.thFired = 1;
            var wpos = new G.Vector3(); o.rig.orb.getWorldPosition(wpos);
            var tyaw = o.rig.root.rotation.y, tfx = Math.sin(tyaw), tfz = Math.cos(tyaw);
            makeFireball(wpos.x + tfx * 0.12, wpos.y, wpos.z + tfz * 0.12, tfx * MA.speed, 1.3, tfz * MA.speed);
          } else if (pv.thT >= MA.dur){ pv.thT = 0; pv.thCD = MA.cdMin + ((o.ph * 2.3) % (MA.cdMax - MA.cdMin)); }
        } else if (pv.thCD <= 0 && !pstat.dead){ pv.thT = 0.0001; pv.thFired = 0; pv.throws++; }
        if (pv.cd <= 0 && pstat.shieldT <= 0 && !pstat.dead && dist <= PV.mage.shieldR){""")

# 7b) passiveUpdate · 仙人：御剑冲刺计时 + orbT 累积
rep("""      } else if (k === 'immortal'){
        // 赐福：玩家靠近 2m 落一枚小光点（+1 计数）；离开 2.6m 后可再次触发
        if (dist <= PV.immortal.blessR && pv.armed && !pstat.dead){""",
    """      } else if (k === 'immortal'){
        // v3.6 御剑前倾加速：每 9s 御剑冲刺 1.8s（巡游提速 2.2 倍、前倾 0.34rad、身后淡金光尾）
        if (pv.dashCD > 0) pv.dashCD = Math.max(0, pv.dashCD - dt);
        // orbX 只累计「提速多出来的相位」：平静期 t2 = t·sp·0.6 + orbX + ph 与 v3.5 完全一致，冲刺期再快 ×mult
        if (pv.dashT > 0){ pv.dashT = Math.max(0, pv.dashT - dt); pv.orbX += dt * o.sp * 0.6 * (PV.act.immortalDash.mult - 1); }
        else if (pv.dashCD <= 0){ pv.dashT = PV.act.immortalDash.dur; pv.dashCD = PV.act.immortalDash.cd; pv.dashes++; }
        // 赐福：玩家靠近 2m 落一枚小光点（+1 计数）；离开 2.6m 后可再次触发
        if (dist <= PV.immortal.blessR && pv.armed && !pstat.dead){""")

# 7c) passiveUpdate · 龙：摆尾加速计时 + 波浪相位/巡游相位累积
rep("""      } else if (k === 'dragon'){
        // 吐息：每 6s 从龙口喷 1.6s 火焰，表演性，不伤玩家
        if (pv.cd > 0) pv.cd = Math.max(0, pv.cd - dt);""",
    """      } else if (k === 'dragon'){
        // v3.6 摆尾加速：每 8.5s 加速摆尾 2.0s（波频 2.0→5.6rad/s、尾端摆幅×2.1、巡游×1.45）
        var DS = PV.act.dragonSurge;
        if (pv.surgeCD > 0) pv.surgeCD = Math.max(0, pv.surgeCD - dt);
        var sgOn = false;
        if (pv.surgeT > 0){ pv.surgeT = Math.max(0, pv.surgeT - dt); sgOn = true; }
        else if (pv.surgeCD <= 0){ pv.surgeT = DS.dur; pv.surgeCD = DS.cd; pv.surges++; sgOn = true; }
        if (sgOn){ pv.orbX += dt * o.sp * 0.6 * (DS.orbitMult - 1); pv.waveX += dt * (DS.waveFast - DS.waveSlow); }   // 平静期与 v3.5 同相
        // 吐息：每 6s 从龙口喷 1.6s 火焰，表演性，不伤玩家
        if (pv.cd > 0) pv.cd = Math.max(0, pv.cd - dt);""")

# 7d) passiveUpdate · 鹿/兔：鹿 calm 吃草计时；逃跑打断吃草
rep("""        var cfg = PV[k];
        if (pv.st === 'calm'){
          if (!pv.armed && dist > cfg.rearmR) pv.armed = true;
          if (pv.armed && dist <= cfg.fleeR && !pstat.dead){
            var ux, uz;""",
    """        var cfg = PV[k];
        if (pv.st === 'calm'){
          if (k === 'deer'){
            // v3.6 低头吃草：calm 时每 9.5–13.5s 低头啃草 2.8s（逃跑会打断，回来后至少隔 4s 再吃）
            var DG = PV.act.deerGraze;
            if (pv.grazeT > 0){ pv.grazeT = Math.max(0, pv.grazeT - dt); }
            else if (pv.grazeCD > 0){ pv.grazeCD -= dt; }
            else { pv.grazeT = DG.dur; pv.grazeCD = DG.cdMin + ((o.ph * 2.7) % (DG.cdMax - DG.cdMin)); pv.grazes = (pv.grazes || 0) + 1; }
          }
          if (!pv.armed && dist > cfg.rearmR) pv.armed = true;
          if (pv.armed && dist <= cfg.fleeR && !pstat.dead){
            if (pv.grazeT) pv.grazeT = 0;
            if (k === 'deer') pv.grazeCD = Math.max(pv.grazeCD || 0, 4.0);
            var ux, uz;""")

# 8) fleeAnim：鹿复位颈角；兔耳在 flee/wait/back 三态的姿态
rep("""        r.head.rotation.x = (pv.st === 'wait') ? -0.28 : (moved ? 0.05 : Math.sin(t * 1.1 + o.ph) * 0.12);
        rp.y = moved ? Math.abs(Math.sin(t * 11 + o.ph)) * 0.05 : 0;
      } else {
        rp.y = moved ? Math.abs(Math.sin(t * 11 + o.ph)) * 0.16 : Math.abs(Math.sin(t * 5 + o.ph)) * 0.03;
        r.head.rotation.x = (pv.st === 'wait') ? -0.22 : 0;
      }""",
    """        r.neck.rotation.x = -0.55 + (pv.st === 'wait' ? 0.12 : 0);
        r.head.rotation.x = (pv.st === 'wait') ? -0.28 : (moved ? 0.05 : Math.sin(t * 1.1 + o.ph) * 0.12);
        rp.y = moved ? Math.abs(Math.sin(t * 11 + o.ph)) * 0.05 : 0;
      } else {
        rp.y = moved ? Math.abs(Math.sin(t * 11 + o.ph)) * 0.16 : Math.abs(Math.sin(t * 5 + o.ph)) * 0.03;
        r.head.rotation.x = (pv.st === 'wait') ? -0.22 : 0;
        // v3.6 兔耳：逃跑贴背 0.55；wait 竖起快速抖动（±0.24rad）；back 半竖 0.25
        if (r.earL){
          if (pv.st === 'wait'){ var ew = Math.sin(t * 32 + o.ph) * 0.24; r.earL.rotation.x = ew; r.earR.rotation.x = -ew; }
          else if (moved){ var back = (pv.st === 'flee') ? 0.55 : 0.25; r.earL.rotation.x = back; r.earR.rotation.x = back; }
          else { r.earL.rotation.x = 0.10; r.earR.rotation.x = 0.10; }
        }
      }""")

# 9) anim 公共：带 orbT 的物种用累积相位（加速不跳位），其余沿用 t 公式
rep("""      var r = o.rig, s = Math.sin(t * 1.3 + o.ph), t2 = t * o.sp * 0.6 + o.ph;""",
    """      var r = o.rig, s = Math.sin(t * 1.3 + o.ph);
      var t2 = t * o.sp * 0.6 + ((o.pv && o.pv.orbX) ? o.pv.orbX : 0) + o.ph;""")

# 10a) anim · 精灵：治疗中双臂前举（施法抬手）
rep("""      if (kb === 'elf'){
        r.root.position.y = Math.abs(s) * 0.02;
        r.armL.rotation.x = s * 0.30; r.armR.rotation.x = -s * 0.30;""",
    """      if (kb === 'elf'){
        r.root.position.y = Math.abs(s) * 0.02;
        // v3.6 施法抬手：治疗中（pv.on>0）双臂前举 1.30rad 并随光环轻摆
        var eh = (o.pv && o.pv.on) ? o.pv.on : 0, EA = PV.act.elfRaise;
        r.armL.rotation.x = s * 0.30 * (1 - eh) - eh * (EA.armX + Math.sin(t * EA.swayHz + o.ph) * EA.sway);
        r.armR.rotation.x = -s * 0.30 * (1 - eh) - eh * (EA.armX - Math.sin(t * EA.swayHz + o.ph) * EA.sway);""")

# 10b) anim · 魔法师：投掷三阶段手臂/宝珠/抬头
rep("""      } else if (kb === 'mage'){
        var mf = (o.pv && o.pv.flash > 0) ? Math.min(1, o.pv.flash * 2.2) : 0;
        r.orb.material.emissiveIntensity = 1.3 + Math.sin(t * 3.1 + o.ph) * 0.6 + mf * 2.6;
        r.armR.rotation.x = -0.15 + s * 0.06 - mf * 1.15; r.head.rotation.y = Math.sin(t * 0.7 + o.ph) * 0.3;
        r.root.position.y = Math.abs(s) * 0.01;""",
    """      } else if (kb === 'mage'){
        var mf = (o.pv && o.pv.flash > 0) ? Math.min(1, o.pv.flash * 2.2) : 0;
        // v3.6 火球投掷表演：蓄势 0.55s 举杖上扬（-0.15→+1.10）→ 前挥 0.22s（→-1.85）→ 收势 0.40s（→-0.15）
        var MT = PV.act.mageThrow, thA = -0.15, thGlow = 0, thHead = 0;
        if (o.pv && o.pv.thT > 0){
          var tt3 = o.pv.thT;
          if (tt3 < MT.wind){ var u3 = tt3 / MT.wind, e3 = u3 * u3 * (3 - 2 * u3); thA = -0.15 + (MT.windX + 0.15) * e3; thGlow = e3 * 1.4; thHead = -0.14 * e3; }
          else if (tt3 < MT.fireAt){ var w3 = (tt3 - MT.wind) / MT.swing; thA = MT.windX + (MT.swingX - MT.windX) * w3; thGlow = 2.6 * (1 - w3 * 0.6); thHead = -0.14; }
          else { var v3 = Math.min(1, (tt3 - MT.fireAt) / MT.recover), e4 = v3 * v3 * (3 - 2 * v3); thA = MT.swingX * (1 - e4) - 0.15 * e4; thGlow = Math.max(0, 1 - v3) * 1.6; thHead = -0.14 * (1 - e4); }
        }
        r.orb.material.emissiveIntensity = 1.3 + Math.sin(t * 3.1 + o.ph) * 0.6 + mf * 2.6 + thGlow;
        r.armR.rotation.x = thA + s * 0.06 * (1 - thGlow * 0.3) - mf * 1.15;
        r.head.rotation.y = Math.sin(t * 0.7 + o.ph) * 0.3; r.head.rotation.x = thHead;
        r.root.position.y = Math.abs(s) * 0.01;""")

# 10c) anim · 鹿吃草 / 兔三连跳+竖耳抖动
rep("""      } else if (kb === 'deer'){
        var w = Math.sin(t * 4 + o.ph);
        for (var i = 0; i < 4; i++) r.legs[i].rotation.x = (i === 0 || i === 3 ? w : -w) * 0.42;
        r.head.rotation.x = Math.sin(t * 1.1 + o.ph) * 0.12;
      } else if (kb === 'rabbit'){
        r.root.position.y = Math.abs(Math.sin(t * 3.2 + o.ph)) * 0.12;
      } else if (kb === 'zombie'){""",
    """      } else if (kb === 'deer'){
        var w = Math.sin(t * 4 + o.ph);
        for (var i = 0; i < 4; i++) r.legs[i].rotation.x = (i === 0 || i === 3 ? w : -w) * 0.42;
        // v3.6 低头吃草：grazeT>0 时颈角 -0.55→+2.20（Δ+2.75，前探下压到草面）、头再下压 +0.68 并 6.5Hz 小幅啃动（0.12 入 / 0.15 出 缓动）
        var DGz = PV.act.deerGraze, gz = 0;
        if (o.pv && o.pv.grazeT > 0){
          var gp = 1 - o.pv.grazeT / DGz.dur;
          gz = gp < 0.12 ? gp / 0.12 : (gp > 0.85 ? (1 - gp) / 0.15 : 1);
          gz = Math.max(0, Math.min(1, gz)); gz = gz * gz * (3 - 2 * gz);
        }
        r.neck.rotation.x = -0.55 + DGz.neckX * gz;
        r.head.rotation.x = gz * (DGz.headX + Math.sin(t * DGz.nibbleHz + o.ph) * 0.07) + (1 - gz) * Math.sin(t * 1.1 + o.ph) * 0.12;
      } else if (kb === 'rabbit'){
        // v3.6 三连跳节奏：周期 ~2.38s，前 70% 连跳三下（每下 ~0.56s），后 30% 静立；耳朵偶尔竖抖
        var RB = PV.act.rabbitJump;
        var hc = ((t * RB.cycle + o.ph * 0.37) % 1 + 1) % 1;
        var h3 = hc < RB.hopFrac ? Math.abs(Math.sin(hc / RB.hopFrac * Math.PI * RB.hops)) : 0;
        r.root.position.y = h3 * RB.hopH;
        var twv = Math.sin(t * 1.9 + o.ph * 2.3);
        var twk = twv > RB.twitchZero ? Math.sin((twv - RB.twitchZero) / (1 - RB.twitchZero) * Math.PI) : 0;
        if (r.earL){
          r.earL.rotation.x = twk * Math.sin(t * RB.twitchHz) * RB.twitchAmp; r.earR.rotation.x = twk * Math.cos(t * RB.twitchHz) * RB.twitchAmp;
          r.earL.rotation.z = 0.15 - h3 * 0.12; r.earR.rotation.z = -0.15 + h3 * 0.12;
        }
      } else if (kb === 'zombie'){""")

# 10d) anim · 仙人：御剑前倾 + 光环快转 + 光尾
rep("""      } else if (kb === 'immortal'){
        r.root.position.y = (o.y == null ? 0.25 : o.y) + Math.sin(t * 1.1 + o.ph) * 0.20;
        r.halo.rotation.z += dt * 0.8;
        r.root.rotation.z = Math.sin(t * 0.8 + o.ph) * 0.05;""",
    """      } else if (kb === 'immortal'){
        // v3.6 御剑前倾加速：dashT>0 时前倾 0.34rad（0.15 渐入 / 0.20 渐出），光环 4.2rad/s 快转，身后每 0.055s 留一枚淡金光尾
        var ID = PV.act.immortalDash, dE = 0;
        if (o.pv && o.pv.dashT > 0){ var dp = 1 - o.pv.dashT / ID.dur; dE = dp < 0.15 ? dp / 0.15 : (dp > 0.80 ? (1 - dp) / 0.20 : 1); dE = Math.max(0, Math.min(1, dE)); dE = dE * dE * (3 - 2 * dE); }
        r.root.position.y = (o.y == null ? 0.25 : o.y) + Math.sin(t * 1.1 + o.ph) * 0.20 * (1 - 0.5 * dE) + 0.08 * dE;
        r.halo.rotation.z += dt * (0.8 + 3.4 * dE);
        r.root.rotation.x = ID.lean * dE;
        r.root.rotation.z = Math.sin(t * 0.8 + o.ph) * 0.05 * (1 - dE);
        if (dE > 0.5 && o.pv){ o.pv.tem += dt; if (o.pv.tem >= ID.trailEvery){ o.pv.tem = 0; makeStreak(r.root.position.x, r.root.position.y + 0.95, r.root.position.z); } }""")

# 10e) anim · 龙：摆尾加速（尾端摆幅随 j 增大、波浪相位加速）
rep("""      } else if (kb === 'dragon'){
        var by = (o.y == null ? 5.5 : o.y);
        for (var j = 0; j < r.segs.length; j++){ r.segs[j].position.y = by + Math.sin(t * 2.0 - j * 0.62 + o.ph) * 0.28;
          r.segs[j].position.x = Math.sin(t * 1.3 - j * 0.5 + o.ph) * 0.42; }
        r.head.rotation.y = Math.sin(t * 1.4 + o.ph) * 0.35;
        r.head.rotation.x = (o.pv && o.pv.breathing) ? -0.18 : 0;
      }""",
    """      } else if (kb === 'dragon'){
        var by = (o.y == null ? 5.5 : o.y), DSg = PV.act.dragonSurge;
        // v3.6 摆尾加速：surgeT>0 时波浪相位加速（2.0→5.6rad/s）、尾端摆幅放大 1+1.10×dgE×jf、上下起伏 +25%
        var dgE = 0;
        if (o.pv && o.pv.surgeT > 0){ var dgp = 1 - o.pv.surgeT / DSg.dur; dgE = dgp < 0.15 ? dgp / 0.15 : (dgp > 0.80 ? (1 - dgp) / 0.20 : 1); dgE = Math.max(0, Math.min(1, dgE)); dgE = dgE * dgE * (3 - 2 * dgE); }
        var dwp = t * DSg.waveSlow + ((o.pv && o.pv.waveX) || 0);
        for (var j = 0; j < r.segs.length; j++){
          var jf = j / (r.segs.length - 1);
          r.segs[j].position.y = by + Math.sin(dwp - j * 0.62 + o.ph) * 0.28 * (1 + DSg.yAmp * dgE * jf);
          r.segs[j].position.x = Math.sin(dwp * 0.65 - j * 0.5 + o.ph) * 0.42 * (1 + DSg.tailAmp * dgE * jf);
        }
        r.head.rotation.y = Math.sin(dwp * 0.7 + o.ph) * 0.35;
        r.head.rotation.x = (o.pv && o.pv.breathing) ? -0.18 : 0;
      }""")

# 11) 自测钩子：passives() 增加动作计数/状态
rep("""on:(o.pv.on||0), flash:(o.pv.flash||0) }; });""",
    """on:(o.pv.on||0), flash:(o.pv.flash||0), throws:(o.pv.throws||0), dashes:(o.pv.dashes||0), surges:(o.pv.surges||0), grazes:(o.pv.grazes||0), thT:(o.pv.thT||0), thFired:(o.pv.thFired||0), dashT:(o.pv.dashT||0), surgeT:(o.pv.surgeT||0), grazeT:(o.pv.grazeT||0) }; });""")

io.open(D + '万象世界_v36.html', 'w', encoding='utf-8').write(s)
io.open(D + '万象世界.html', 'w', encoding='utf-8').write(s)
print('BUILT v36 bytes=%d' % len(s.encode('utf-8')))