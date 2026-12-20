# -*- coding: utf-8 -*-
# v3.7 技能 v1.7 + 丧尸扑抓骤停：
#   01 v1.7：城镇街道/高楼大厦丧尸接入 连斩·定身符·星火；仙人赐福「三枚仙缘」落地（回血 20 + 金辉护体 2.5s 挡一击）
#   03：丧尸扑抓骤停（前摇 0.5s 后仰举臂 → 前扑 0.22s / 7.5m/s 抓 8 点 → 骤停 0.6s 前倾 → CD 3.5–5s）
# 读 v36 写 v37
import io

D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
s = io.open(D + '万象世界_v36.html', encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, ('count', s.count(a), a[:160])
    s = s.replace(a, b)


# 0) 标题
rep('<title>道 · 万象世界 v3.6（动作补缺 v1.6 · 精灵施法抬手 · 魔法师火球投掷 · 仙人御剑前倾 · 鹿低头吃草 · 兔竖耳抖动/三连跳 · 龙摆尾加速 · 物种被动 v1.5 · 动作技能 v1.4 · 12 场景',
    '<title>道 · 万象世界 v3.7（全域丧尸交互 v1.7 · 城镇/大厦丧尸接定身符·星火·连斩 · 仙人赐福三枚成「仙缘」 · 丧尸扑抓骤停 · 动作补缺 v1.6 · 物种被动 v1.5 · 动作技能 v1.4 · 12 场景')

# 1) HUD 仙缘 chip（CSS + HTML）
rep("  .hud .chips span#relicChip { color:#ffe39a; background:rgba(255,212,122,.09); border-color:rgba(255,212,122,.30); }",
    "  .hud .chips span#relicChip { color:#ffe39a; background:rgba(255,212,122,.09); border-color:rgba(255,212,122,.30); }\n  .hud .chips span#blessChip { color:#ffecb0; background:rgba(255,224,138,.10); border-color:rgba(255,224,138,.34); }")
rep('<span id="hpChip">气血 100</span> · <span id="monChip">妖 0 / 5</span>',
    '<span id="hpChip">气血 100</span> · <span id="blessChip">仙缘 0/3</span> · <span id="monChip">妖 0 / 5</span>')

# 2) pstat 新增仙缘字段
rep("  var pstat = { hp:100, max:100, inv:0, atkT:-1, kills:0, dead:false, regenT:0, shieldT:0, bless:0,",
    "  var pstat = { hp:100, max:100, inv:0, atkT:-1, kills:0, dead:false, regenT:0, shieldT:0, bless:0, blessUsed:0, blessT:0,")
rep("  var hpChipEl = document.getElementById('hpChip'), monChipEl = document.getElementById('monChip');",
    "  var hpChipEl = document.getElementById('hpChip'), monChipEl = document.getElementById('monChip'), blessChipEl = document.getElementById('blessChip');")

# 3) 连斩 / 定身符 / 星火：去掉仅雨隘限制，全域丧尸可交互
rep("""    if (World.isRain() && Life && Life.zombies){
      var zs = Life.zombies(World.cur());""",
    """    if (Life && Life.zombies){   // v3.7 全域：雨隘 / 城镇街道 / 高楼大厦的丧尸都可被连斩砍倒
      var zs = Life.zombies(World.cur());""")
rep("        if (World.isRain() && Life && Life.zombies){ var zs3 = Life.zombies(World.cur());",
    "        if (Life && Life.zombies){ var zs3 = Life.zombies(World.cur());")
rep("          setBubble('定身符镇住倒地的丧尸——<b>它起不来了</b>。', 1800); return true; }",
    "          setBubble('定身符镇住丧尸——<b>它起不来了</b>。', 1800); return true; }")
rep("              if (Math.sqrt(zdx2*zdx2 + zdz2*zdz2) < 0.85){ Life.hurtZ(zz, 'star'); Snd.hit(); gone = true; break; }",
    "              if (Math.sqrt(zdx2*zdx2 + zdz2*zdz2) < 0.85){ if (Life.hurtZ(zz, 'star')) setBubble(zz.st === 'stopped' ? '星火吞没倒地的丧尸——<b>它起不来了</b>。' : '星火打中丧尸——<b>倒地三息便起</b>；定身符能按住它。', 2200); Snd.hit(); gone = true; break; }")
rep("          if (!gone && World.isRain() && Life && Life.zombies){",
    "          if (!gone && Life && Life.zombies){")

# 3b) 雨隘 5 怪只在雨隘生效：非雨隘场景里不可被连斩/定身符/星火选中（原先会隔场景打到看不见的怪）
rep("    var fx2 = Math.sin(look.yaw), fz2 = Math.cos(look.yaw);\n    for (var i=0;i<monsters.length;i++){",
    "    var fx2 = Math.sin(look.yaw), fz2 = Math.cos(look.yaw);\n    for (var i=0; World.isRain() && i<monsters.length;i++){")
rep("        var best = null, bd = 6.0;\n        for (var i=0;i<monsters.length;i++){",
    "        var best = null, bd = 6.0;\n        for (var i=0; World.isRain() && i<monsters.length;i++){")
rep("          for (var j=0;j<monsters.length;j++){ var m = monsters[j]; if (m.dead || m.removed) continue;",
    "          for (var j=0; World.isRain() && j<monsters.length;j++){ var m = monsters[j]; if (m.dead || m.removed) continue;")

# 4) 受击：仙缘金辉挡一击
rep("""    if (pstat.dead) return;
    if (pstat.shieldT > 0){ pstat.shieldT = 0; if (typeof Life !== 'undefined' && Life && Life.shieldBreak) Life.shieldBreak(); return; }
""",
    """    if (pstat.dead) return;
    if (pstat.shieldT > 0){ pstat.shieldT = 0; if (typeof Life !== 'undefined' && Life && Life.shieldBreak) Life.shieldBreak(); return; }
    if (pstat.blessT > 0){ pstat.blessT = 0; pstat.inv = 0.6; if (typeof Life !== 'undefined' && Life && Life.blessBreak) Life.blessBreak(); setBubble('仙缘金辉化去这一击。', 1500); return; }
""")

# 5) PV 新参数 + blessMesh
rep("""      dragonSurge:   { cd:8.5, dur:2.0, waveSlow:2.0, waveFast:5.6, orbitMult:1.45, tailAmp:1.10, yAmp:0.25 }        // 龙·摆尾加速
    };
    var fxParticles = [];          // 龙吐息火粒 / 仙人光点（挂 scene，短命自清）
    var shieldMesh = null, shieldBreakT = 0;""",
    """      dragonSurge:   { cd:8.5, dur:2.0, waveSlow:2.0, waveFast:5.6, orbitMult:1.45, tailAmp:1.10, yAmp:0.25 }        // 龙·摆尾加速
    };
    // v3.7 01 v1.7：仙人赐福计数落地——每 3 枚「仙缘」凝成一缕仙气：气血 +20（不超上限）+ 金辉护体 2.5s（挡下一击）
    PV.blessUse = { need:3, heal:20, shDur:2.5 };
    // v3.7 03：丧尸扑抓骤停（前摇 0.5s 后仰举臂 → 0.22s 沿锁定方向 7.5m/s 前扑抓 8 点 → 0.6s 前倾刹停 → 回 walk 进 CD）
    PV.zombieGrab = { range:2.6, pre:0.5, lunge:0.22, speed:7.5, hitR:0.95, dmg:8, stun:0.6, cdMin:3.5, cdMax:5.0 };
    var fxParticles = [];          // 龙吐息火粒 / 仙人光点（挂 scene，短命自清）
    var shieldMesh = null, shieldBreakT = 0;
    var blessMesh = null;          // v3.7 仙缘金辉护体罩""")

# 6) 金辉罩 + 金环 + 破罩
rep("""      scene.add(shieldMesh);
      return shieldMesh;
    }""",
    """      scene.add(shieldMesh);
      return shieldMesh;
    }
    // v3.7 仙缘金辉护体罩（金色薄壳，blessT>0 时跟随玩家，挡下一击即散）
    function blessEnsure(){
      if (blessMesh) return blessMesh;
      var mat = new G.MeshBasicMaterial({ color:0xffd866, transparent:true, opacity:0.22, side:G.FrontSide, depthWrite:false, blending:G.AdditiveBlending });
      blessMesh = new G.Mesh(new G.SphereGeometry(0.92, 20, 14), mat);
      blessMesh.visible = false; blessMesh.renderOrder = 5;
      scene.add(blessMesh);
      return blessMesh;
    }
    function blessBreak(){ pstat.blessT = 0; if (blessMesh) blessMesh.visible = false; }
    // v3.7 三枚仙缘凝成时的地面金环（0.8s 扩开淡出）
    function makeBlessRing(x, z){
      var me = new G.Mesh(new G.TorusGeometry(0.62, 0.05, 8, 28), new G.MeshBasicMaterial({ color:0xffe08a, transparent:true, opacity:0.95, depthWrite:false }));
      me.rotation.x = Math.PI / 2; me.position.set(x, 0.07, z); me.renderOrder = 6; scene.add(me);
      fxParticles.push({ mesh:me, kind:'bring', t:0, life:0.8 });
    }""")

# 7) stepParticles：bring 金环扩开淡出
rep("""        } else if (p.kind === 'streak'){
          var ssc = 1.0 - u * 0.45; p.mesh.scale.set(ssc, ssc, 1);
          p.mesh.material.opacity = 0.55 * (1 - u);
        } else {""",
    """        } else if (p.kind === 'streak'){
          var ssc = 1.0 - u * 0.45; p.mesh.scale.set(ssc, ssc, 1);
          p.mesh.material.opacity = 0.55 * (1 - u);
        } else if (p.kind === 'bring'){
          var bsc = 1 + u * 1.6; p.mesh.scale.set(bsc, bsc, 1);
          p.mesh.material.opacity = 0.95 * (1 - u);
        } else {""")

# 8) clearPassiveFx 清仙缘
rep("""      if (shieldMesh) shieldMesh.visible = false;
      if (pstat) pstat.shieldT = 0;
    }""",
    """      if (shieldMesh) shieldMesh.visible = false;
      if (blessMesh) blessMesh.visible = false;
      if (pstat){ pstat.shieldT = 0; pstat.blessT = 0; }
    }""")

# 9) passiveWorld：金辉罩随玩家 + 倒计时
rep("""      } else if (shieldMesh && shieldMesh.visible){ shieldMesh.visible = false; }
      stepParticles(dt);""",
    """      } else if (shieldMesh && shieldMesh.visible){ shieldMesh.visible = false; }
      // v3.7 仙缘金辉（2.5s，金壳随玩家轻脉动）
      if (pstat.blessT > 0){
        pstat.blessT = Math.max(0, pstat.blessT - dt);
        var bm = blessEnsure(); bm.visible = true;
        bm.position.set(player.x, 0.98 + (player.jy || 0), player.z);
        var bss = 1 + Math.sin(t * 7.5) * 0.04; bm.scale.set(bss, bss, bss);
        bm.material.opacity = 0.22 + 0.08 * Math.sin(t * 6.2) + (pstat.blessT < 0.4 ? (0.4 - pstat.blessT) * 0.7 : 0);
      } else if (blessMesh && blessMesh.visible){ blessMesh.visible = false; }
      stepParticles(dt);""")

# 10) 仙人赐福：三枚成仙缘
rep("""        if (dist <= PV.immortal.blessR && pv.armed && !pstat.dead){
          pv.armed = false; pv.n++; pstat.bless = (pstat.bless || 0) + 1;
          var ang = pstat.bless * 2.1 + o.ph;
          var cl = clampToZone(player.x + Math.cos(ang) * 0.55, player.z + Math.sin(ang) * 0.55, curIdx);
          makeMote(cl[0], cl[1]);
          setBubble('仙人赐福——小光点落在你脚边（第 ' + pstat.bless + ' 枚）', 2400);
        } else if (!pv.armed && dist > pv.rearmR){ pv.armed = true; }""",
    """        if (dist <= PV.immortal.blessR && pv.armed && !pstat.dead){
          pv.armed = false; pv.n++; pstat.bless = (pstat.bless || 0) + 1;
          var ang = pstat.bless * 2.1 + o.ph;
          var cl = clampToZone(player.x + Math.cos(ang) * 0.55, player.z + Math.sin(ang) * 0.55, curIdx);
          makeMote(cl[0], cl[1]);
          setBubble('仙人赐福——小光点落在你脚边（第 ' + pstat.bless + ' 枚）', 2400);
          var BU = PV.blessUse;
          if (blessChipEl) blessChipEl.textContent = '仙缘 ' + pstat.bless + '/' + BU.need;
          if (pstat.bless >= BU.need){
            // v3.7 计数落地：三枚仙缘 → 回血 20 + 金辉护体 2.5s
            pstat.bless = 0; pstat.blessUsed = (pstat.blessUsed || 0) + 1;
            var hpb = pstat.hp; pstat.hp = Math.min(pstat.max, pstat.hp + BU.heal);
            var healed = Math.round(pstat.hp - hpb);
            pstat.blessT = BU.shDur;
            if (hpChipEl) hpChipEl.textContent = '气血 ' + Math.round(pstat.hp);
            if (blessChipEl) blessChipEl.textContent = '仙缘 0/' + BU.need;
            makeBlessRing(player.x, player.z);
            setBubble('三枚仙缘凝成一缕仙气——<b>气血 +' + healed + '，金辉护体 ' + BU.shDur + ' 秒</b>（第 ' + pstat.blessUsed + ' 次）', 3000);
          }
        } else if (!pv.armed && dist > pv.rearmR){ pv.armed = true; }""")

# 11) zombiePose + hurtZombie 重写
rep("""    // v3.4 丧尸：倒地 → 3s 后撑地复起；倒地时被定身符/星火打中 → 镇住不再起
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
    }""",
    """    // v3.4 丧尸：倒地 → 3s 后撑地复起；倒地时被定身符/星火打中 → 镇住不再起
    // v3.7：全域丧尸（雨隘/城镇/高楼大厦）+ 扑抓骤停（pre 前摇 → lunge 前扑 → stun 骤停）
    function zombiePose(o, dt){
      var r = o.rig, ZA = PV.zombieGrab; o.zt = (o.zt || 0) + dt;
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
        if (o.zt >= 0.7){ o.st = 'walk'; o.zt = 0; r.root.rotation.x = 0; r.root.position.y = 0; r.armL.rotation.x = -1.45; r.armR.rotation.x = -1.35; r.legL.rotation.x = 0; r.legR.rotation.x = 0;
          o.zaCD = ZA.cdMin + ((o.ph * 1.3) % (ZA.cdMax - ZA.cdMin)); o.zaHit = false; }
      } else if (o.st === 'stopped'){
        r.root.rotation.x = -1.42; r.root.position.y = 0.20;
        r.armL.rotation.x = -2.2; r.armR.rotation.x = -2.2; r.head.rotation.z = 0.55; r.legL.rotation.x = 0.2; r.legR.rotation.x = -0.1;
      } else if (o.st === 'pre'){
        // 前摇 0.5s：转身盯住玩家，后仰蓄势、双臂高抬微抖（≥0.3s 可躲）
        var pu = Math.min(1, o.zt / ZA.pre), pe = pu * pu * (3 - 2 * pu);
        var pdx = player.x - r.root.position.x, pdz = player.z - r.root.position.z;
        if (pdx || pdz) r.root.rotation.y = Math.atan2(pdx, pdz);
        r.root.rotation.x = -0.30 * pe; r.root.position.y = 0.03 * pe;
        var tr = Math.sin(o.zt * 34 + o.ph) * 0.10 * pe;
        r.armL.rotation.x = -1.45 - 1.00 * pe + tr; r.armR.rotation.x = -1.35 - 1.05 * pe - tr;
        r.legL.rotation.x = 0.20 * pe; r.legR.rotation.x = -0.20 * pe;
        r.head.rotation.z = 0.22 + 0.16 * pe;
        if (o.zt >= ZA.pre){
          o.st = 'lunge'; o.zt = 0; o.zaHit = false; o.attacks = (o.attacks || 0) + 1;
          var ldx = player.x - r.root.position.x, ldz = player.z - r.root.position.z, ld = Math.sqrt(ldx * ldx + ldz * ldz) || 0.001;
          o.zaDX = ldx / ld; o.zaDZ = ldz / ld;
        }
      } else if (o.st === 'lunge'){
        // 前扑 0.22s：沿锁定方向 7.5m/s 冲出（≈1.65m），双臂前抓；擦到玩家（0.95m）扣 8 点
        r.root.position.x += o.zaDX * ZA.speed * dt; r.root.position.z += o.zaDZ * ZA.speed * dt;
        r.root.rotation.x = 0.26; r.root.position.y = 0.05;
        r.armL.rotation.x = -1.82; r.armR.rotation.x = -1.78;
        r.legL.rotation.x = 0.44; r.legR.rotation.x = -0.40;
        r.head.rotation.z = 0.32;
        if (!o.zaHit && !pstat.dead){
          var hdx = player.x - r.root.position.x, hdz = player.z - r.root.position.z;
          if (Math.sqrt(hdx * hdx + hdz * hdz) < ZA.hitR){
            o.zaHit = true; o.grabs = (o.grabs || 0) + 1;
            var hpB = pstat.hp; hurtPlayer(ZA.dmg, r.root.position.x, r.root.position.z);
            if (pstat.hp < hpB) setBubble('丧尸扑上来抓了一把——<b>气血 −' + Math.round(hpB - pstat.hp) + '</b>。', 1500);
          }
        }
        if (o.zt >= ZA.lunge){ o.st = 'stun'; o.zt = 0; }
      } else if (o.st === 'stun'){
        // 骤停 0.6s：扑完猛地刹住，身体前倾定住一瞬再缓回正（前 15% 压到最前，后 28% 收势）
        var su = Math.min(1, o.zt / ZA.stun);
        var se = su < 0.15 ? su / 0.15 : (su > 0.72 ? (1 - su) / 0.28 : 1);
        se = Math.max(0, Math.min(1, se));
        r.root.rotation.x = 0.36 * se; r.root.position.y = 0.02 * se;
        r.armL.rotation.x = -1.62 - 0.20 * se; r.armR.rotation.x = -1.58 - 0.20 * se;
        r.legL.rotation.x = 0.30 * se; r.legR.rotation.x = -0.26 * se;
        r.head.rotation.z = 0.26;
        if (o.zt >= ZA.stun){
          o.st = 'walk'; o.zt = 0; r.root.rotation.x = 0; r.root.position.y = 0;
          r.armL.rotation.x = -1.45; r.armR.rotation.x = -1.35; r.legL.rotation.x = 0; r.legR.rotation.x = 0; r.head.rotation.z = 0.22;
          o.zaCD = ZA.cdMin + ((o.ph * 1.3) % (ZA.cdMax - ZA.cdMin)); o.zaHit = false;
        }
      }
    }
    function hurtZombie(o, kind){
      if (!o || o.k !== 'zombie') return false;
      if (o.st === 'stopped') return false;
      if (kind === 'seal'){ o.st = 'stopped'; o.zt = 0; o.downKind = 'seal'; return true; }      // v3.7 定身符直接镇住（行走/扑抓/倒地皆可）
      if (o.st === 'down'){ if (kind === 'star'){ o.st = 'stopped'; o.zt = 0; o.downKind = 'star'; return true; } o.zt = 0; return false; }
      o.st = 'down'; o.zt = 0; o.downKind = kind || 'hit'; return true;
    }""")

# 12) anim 公共：丧尸行走位置缓动（扑抓后平滑回巡）
rep("""      var dx = nx - r.root.position.x, dz = nz - r.root.position.z;
      r.root.position.x = nx; r.root.position.z = nz;
      if (dx * dx + dz * dz > 1e-7) r.root.rotation.y = Math.atan2(dx, dz);""",
    """      var dx = nx - r.root.position.x, dz = nz - r.root.position.z;
      if (o.k === 'zombie'){ var kzw = 1 - Math.exp(-5 * dt); r.root.position.x += (nx - r.root.position.x) * kzw; r.root.position.z += (nz - r.root.position.z) * kzw; }   // v3.7 丧尸：扑抓后平滑巡回
      else { r.root.position.x = nx; r.root.position.z = nz; }
      if (dx * dx + dz * dz > 1e-7) r.root.rotation.y = Math.atan2(dx, dz);""")

# 13) anim · 丧尸 walk：触发扑抓前摇
rep("""      } else if (kb === 'zombie'){
        r.root.position.y = Math.abs(s) * 0.02;
        r.armL.rotation.x = -1.45 + s * 0.12; r.armR.rotation.x = -1.35 - s * 0.12;
        r.legL.rotation.x = s * 0.28; r.legR.rotation.x = -s * 0.28;
        r.head.rotation.z = 0.22 + Math.sin(t * 1.7 + o.ph) * 0.08;
      } else if (kb === 'immortal'){""",
    """      } else if (kb === 'zombie'){
        // v3.7 扑抓骤停：玩家进 2.6m 且 CD 到点 → 进前摇 pre（0.5s 后仰举臂 → lunge 前扑 → stun 骤停）
        var ZA = PV.zombieGrab;
        if (o.zaCD > 0) o.zaCD = Math.max(0, o.zaCD - dt);
        var zpx = player.x - r.root.position.x, zpz = player.z - r.root.position.z, zpd = Math.sqrt(zpx * zpx + zpz * zpz);
        if (o.zaCD <= 0 && !pstat.dead && zpd < ZA.range && zpd > 0.05){
          o.st = 'pre'; o.zt = 0; o.zaHit = false; o.pres = (o.pres || 0) + 1;
          zombiePose(o, dt); return;
        }
        r.root.position.y = Math.abs(s) * 0.02;
        r.armL.rotation.x = -1.45 + s * 0.12; r.armR.rotation.x = -1.35 - s * 0.12;
        r.legL.rotation.x = s * 0.28; r.legR.rotation.x = -s * 0.28;
        r.head.rotation.z = 0.22 + Math.sin(t * 1.7 + o.ph) * 0.08;
      } else if (kb === 'immortal'){""")

# 14) spawn 初始化扑抓字段
rep("        live[key].push({ k:it[0], rig:rig, x:it[1], z:it[2], y:it[4] == null ? null : it[4], ph:i * 1.9, sp:0.5 + (i % 3) * 0.14, r:r, yaw:rig.root.rotation.y, st: it[0] === 'zombie' ? 'walk' : '', zt:0, downKind:'', pv:null });",
    "        live[key].push({ k:it[0], rig:rig, x:it[1], z:it[2], y:it[4] == null ? null : it[4], ph:i * 1.9, sp:0.5 + (i % 3) * 0.14, r:r, yaw:rig.root.rotation.y, st: it[0] === 'zombie' ? 'walk' : '', zt:0, downKind:'', pv:null, zaCD: it[0] === 'zombie' ? 2.0 + ((i * 0.7) % 2.0) : 0, attacks:0, grabs:0, pres:0, zaHit:false, zaDX:0, zaDZ:0 });")

# 15) Life 返回：仙缘状态 + 扑抓参数
rep("             shieldBreak: function(){ pstat.shieldT = 0; if (shieldMesh) shieldMesh.visible = false; },",
    "             shieldBreak: function(){ pstat.shieldT = 0; if (shieldMesh) shieldMesh.visible = false; },\n             bless: function(){ return { t: pstat.blessT || 0, used: pstat.blessUsed || 0, visible: !!(blessMesh && blessMesh.visible) }; },\n             blessBreak: blessBreak, grab: PV.zombieGrab,")

io.open(D + '万象世界_v37.html', 'w', encoding='utf-8').write(s)
io.open(D + '万象世界.html', 'w', encoding='utf-8').write(s)
print('BUILT v37 bytes=%d' % len(s.encode('utf-8')))