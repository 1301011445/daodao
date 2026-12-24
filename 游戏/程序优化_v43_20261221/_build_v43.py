# -*- coding: utf-8 -*-
# v4.3 程序优化：读 v42 → ①静态合批器 Bake（每场景根 / 雨隘静态组 / 石板路 按材质合并几何，draw call 大降）
#   ②tick 零分配（相机 lerp 复用向量、雨隘 bounds 缓存、灯笼/碎片改 for 循环）③2D 立绘模式跳过 3D 主角骨架 animate
#   ④材质缓存上限 400→1500（更多同色材质复用）⑤手机竖屏像素比封顶 1.5
import io, hashlib
S = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
s = io.open(S + '万象世界_v42.html', encoding='utf-8').read()

def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:100])
    s = s.replace(old, new)

# 0) 材质缓存上限 400 → 1500（mat / bmat 两处）
rep("var m = new G.MeshStandardMaterial(p); if (__mcn < 400){ __mc[k] = m; __mcn++; } return m; }",
    "var m = new G.MeshStandardMaterial(p); if (__mcn < 1500){ __mc[k] = m; __mcn++; } return m; }   // v4.3：缓存上限 400→1500，同色同参材质更多复用", 1)
rep("var m = new G.MeshBasicMaterial(p); if (__mcn < 400){ __mc[k] = m; __mcn++; } return m; }",
    "var m = new G.MeshBasicMaterial(p); if (__mcn < 1500){ __mc[k] = m; __mcn++; } return m; }", 1)

# 1) Bake 模块：插在 WorldKit 之前
BAKE = r'''  // ==================== 静态合批器 Bake v1（v4.3 程序优化）====================
  // 场景里不动的网格按「同一材质」合并成 1 个 BufferGeometry：draw call 从「每件 1 次」降到「每材质 1 次」。
  // 动态物体（被场景 upd 驱动的、带 shimmer/wave 的水面、灯/点/精灵、透明材质、带子节点/多属性的网格）一律跳过；
  // 合批后把原网格摘掉，空出来的顶点缓冲顺手 dispose。行为、数值、动画、朝向逻辑零改动。
  var Bake = (function(){
    var T = THREE;
    var _m4 = new T.Matrix4(), _inv = new T.Matrix4(), _n3 = new T.Matrix3(), _v = new T.Vector3();
    var STATS = { calls:0, groups:0, before:0, after:0 };

    function geoOK(me){
      if (!me || me.isSkinnedMesh || me.isInstancedMesh || !me.isMesh) return false;
      if (me.children && me.children.length) return false;
      var m = me.material;
      if (!m || Array.isArray(m) || !(m.isMeshStandardMaterial || m.isMeshBasicMaterial)) return false;
      if (m.transparent || m.opacity < 1) return false;
      if (me.renderOrder) return false;
      var ud = me.userData || {};
      if (ud.shimmer || ud.wave || ud.noBake || ud.dynamic) return false;
      var g = me.geometry;
      if (!g || !g.attributes || !g.attributes.position || !g.attributes.normal) return false;
      if (g.morphAttributes && g.morphAttributes.position && g.morphAttributes.position.length) return false;
      for (var k in g.attributes){ if (k !== 'position' && k !== 'normal' && k !== 'uv') return false; }   // 注：Box/Cylinder 等自带多组 g.groups，单材质时无影响，不据此排除
      if (m.map && !g.attributes.uv) return false;
      return true;
    }

    // 把 list 里同材质的网格合并成一个；新网格挂到 parent 下（几何已转到 parent 的局部空间）
    function mergeList(parent, list){
      if (!list || list.length < 2) return 0;
      var i, j;
      var buckets = {}, keys = [];
      for (i = 0; i < list.length; i++){
        var k = list[i].material.uuid;
        if (!buckets[k]){ buckets[k] = []; keys.push(k); }
        buckets[k].push(list[i]);
      }
      parent.updateMatrixWorld(true);
      _inv.copy(parent.matrixWorld).invert();
      var before = list.length, after = 0, done = [];
      for (var b = 0; b < keys.length; b++){
        var arr = buckets[keys[b]];
        if (arr.length < 2) continue;                      // 单件不成批
        var totalV = 0, totalI = 0, hasUV = true;
        for (i = 0; i < arr.length; i++){
          var g0 = arr[i].geometry; totalV += g0.attributes.position.count;
          totalI += g0.index ? g0.index.count : g0.attributes.position.count;
          if (!g0.attributes.uv) hasUV = false;
        }
        var pos = new Float32Array(totalV * 3), nor = new Float32Array(totalV * 3), uv = hasUV ? new Float32Array(totalV * 2) : null;
        var idx = totalV > 65535 ? new Uint32Array(totalI) : new Uint16Array(totalI);
        var vo = 0, io = 0;
        for (i = 0; i < arr.length; i++){
          var me = arr[i], geo = me.geometry;
          me.updateWorldMatrix(true, false);
          _m4.multiplyMatrices(_inv, me.matrixWorld);      // world → parent 局部
          _n3.getNormalMatrix(_m4);
          var pa = geo.attributes.position, na = geo.attributes.normal, ua = geo.attributes.uv;
          var vc = pa.count, pArr = pa.array, nArr = na.array, uArr = ua ? ua.array : null;
          var pS = pa.itemSize, nS = na.itemSize, uS = ua ? ua.itemSize : 2;
          for (j = 0; j < vc; j++){
            _v.set(pArr[j*pS], pArr[j*pS+1], pArr[j*pS+2]).applyMatrix4(_m4);
            pos[(vo+j)*3] = _v.x; pos[(vo+j)*3+1] = _v.y; pos[(vo+j)*3+2] = _v.z;
            _v.set(nArr[j*nS], nArr[j*nS+1], nArr[j*nS+2]).applyMatrix3(_n3);
            var nl = _v.length() || 1;
            nor[(vo+j)*3] = _v.x / nl; nor[(vo+j)*3+1] = _v.y / nl; nor[(vo+j)*3+2] = _v.z / nl;
            if (uv){ uv[(vo+j)*2] = uArr ? uArr[j*uS] : 0; uv[(vo+j)*2+1] = uArr ? uArr[j*uS+1] : 0; }
          }
          // 负行列式（镜像缩放）→ 翻转绕序，免得合并后面朝里
          var flip = _m4.determinant() < 0;
          if (geo.index){
            var ia = geo.index.array, ic = ia.length;
            for (j = 0; j < ic; j += 3){
              idx[io+j] = ia[j] + vo;
              idx[io+j+1] = (flip ? ia[j+2] : ia[j+1]) + vo;
              idx[io+j+2] = (flip ? ia[j+1] : ia[j+2]) + vo;
            }
            io += ic;
          } else {
            for (j = 0; j < vc; j += 3){
              idx[io+j] = vo + j; idx[io+j+1] = vo + (flip ? j+2 : j+1); idx[io+j+2] = vo + (flip ? j+1 : j+2);
            }
            io += vc;
          }
          vo += vc;
        }
        var mg = new T.BufferGeometry();
        mg.setAttribute('position', new T.BufferAttribute(pos, 3));
        mg.setAttribute('normal', new T.BufferAttribute(nor, 3));
        if (uv) mg.setAttribute('uv', new T.BufferAttribute(uv, 2));
        mg.setIndex(new T.BufferAttribute(idx, 1));
        mg.computeBoundingBox(); mg.computeBoundingSphere();
        var mesh = new T.Mesh(mg, arr[0].material);
        mesh.name = 'bake:' + arr.length;
        mesh.matrixAutoUpdate = false; mesh.matrix.identity();
        parent.add(mesh);
        after++; for (i = 0; i < arr.length; i++) done.push(arr[i]);
      }
      if (!done.length) return 0;
      // 摘掉原网格 + 回收只在被合并网格里用到的几何
      var cand = [];
      for (i = 0; i < done.length; i++){ if (done[i].parent) done[i].parent.remove(done[i]); cand.push(done[i].geometry); }
      var used = {};
      if (scene) scene.traverse(function(c){ if (c.isMesh && c.geometry) used[c.geometry.uuid] = 1; });
      for (i = 0; i < cand.length; i++){ var cg = cand[i]; if (cg && !used[cg.uuid]){ try { cg.dispose(); } catch(e){} } }
      STATS.groups++; STATS.before += before; STATS.after += after;
      return { before: before, after: after };
    }

    function collect(root, excludeIds, badMats){
      var out = [];
      root.traverse(function(o){
        if (o === root) return;
        if (excludeIds && excludeIds[o.id]) return;
        if (!geoOK(o)) return;
        if (badMats && badMats[o.material.uuid]) return;
        out.push(o);
      });
      return out;
    }

    // 场景分区：先拨两下 upd 看谁在动（矩阵/可见性/材质参数变了就整棵子树跳过），再合批剩下的
    function zone(root, api){
      if (!root) return null;
      var objs = [], mats = [], seen = {};
      root.traverse(function(o){
        objs.push(o);
        if (o.isMesh && o.material && !Array.isArray(o.material) && !seen[o.material.uuid]){ seen[o.material.uuid] = 1; mats.push(o.material); }
      });
      var dyn = {}, badMats = {};
      if (api && api.upd){
        root.updateMatrixWorld(true);
        var base = objs.map(function(o){ var e = o.matrixWorld.elements; return [e[0],e[1],e[2],e[3],e[4],e[5],e[6],e[7],e[8],e[9],e[10],e[11],e[12],e[13],e[14],e[15], o.visible ? 1 : 0]; });
        function msnap(m){ return [m.emissiveIntensity, m.opacity, m.color ? m.color.getHex() : 0, m.emissive ? m.emissive.getHex() : 0, m.envMapIntensity || 0, m.map ? m.map.offset.x : 0, m.map ? m.map.offset.y : 0]; }
        var mbase = mats.map(msnap);
        var sims = [[0.016, 1.2], [0.016, 10.4], [0.016, 3.3]];
        for (var s = 0; s < sims.length; s++){
          try { api.upd(sims[s][0], sims[s][1]); } catch(e){}
          root.updateMatrixWorld(true);
          for (var j = 0; j < objs.length; j++){
            var o = objs[j]; if (dyn[o.id]) continue;
            var e = o.matrixWorld.elements, b = base[j], ch = (o.visible ? 1 : 0) !== b[16];
            if (!ch) for (var q = 0; q < 16; q++){ if (Math.abs(e[q] - b[q]) > 1e-6){ ch = true; break; } }
            if (ch) o.traverse(function(c){ dyn[c.id] = 1; });
          }
          for (var j2 = 0; j2 < mats.length; j2++){
            var cur = msnap(mats[j2]), mb = mbase[j2];
            for (var q2 = 0; q2 < cur.length; q2++){ if (cur[q2] !== mb[q2]){ badMats[mats[j2].uuid] = 1; break; } }
          }
        }
      }
      var list = collect(root, dyn, badMats);
      var st = mergeList(root, list);
      if (api && api.upd){ try { api.upd(0.0001, 0); } catch(e){} }   // 复位模拟拨动的状态
      return st || null;
    }

    function markBusy(o, busy){ if (o && o.isObject3D) o.traverse(function(c){ busy[c.id] = 1; }); }
    function markAny(x, busy){
      if (!x) return; if (x.isObject3D){ markBusy(x, busy); return; }
      if (typeof x === 'object'){ for (var k in x){ var v = x[k]; if (v && v.isObject3D) markBusy(v, busy); } }
    }

    // 雨隘（0 号场景，不在 zone root 里）：静态顶层组 + 顶层散件（石板路）各合成一批
    function rain(){
      if (window.__bakeRainDone) return window.__bakeRainStats || null;
      window.__bakeRainDone = true;
      var busy = {};
      try {
        markBusy(hero, busy); markBusy(sprite, busy); markBusy(mountSprite, busy); markBusy(shadow, busy); markBusy(gate, busy);
        if (monsters) for (var mi = 0; mi < monsters.length; mi++) markAny(monsters[mi], busy);
        if (shards) for (var si2 = 0; si2 < shards.length; si2++) markBusy(shards[si2], busy);
        if (Life && Life.zombies) markAny(Life.zombies(0), busy);
        if (Props && Props._groups) for (var pk in Props._groups) markBusy(Props._groups[pk], busy);
        if (Story){ if (Story.npcs) markBusy(Story.npcs, busy); if (Story.relics) markBusy(Story.relics, busy); }
        if (Skills && Skills.projs) markBusy(Skills.projs, busy);
      } catch(e){ if (window.console) console.warn('[Bake.rain busy]', e); }
      var top = scene.children.slice(), single = [], res = { groups:[], singles:null };
      top.forEach(function(o){
        if (o.isGroup && o.visible){
          var n = 0, bad = false;
          o.traverse(function(c){
            if (bad) return;
            if (busy[c.id] || c.isLight || c.isPoints || c.isSprite || c.isLine) { bad = true; return; }
            if (c.isMesh) n++;
          });
          if (!bad && n >= 16){ var st = mergeList(o, collect(o, busy, null)); if (st) res.groups.push(st); }
        } else if (o.isMesh && o !== ground && o.visible && !busy[o.id]) single.push(o);
      });
      // 顶层散件（雨隘石板路 26 块等）合成 1 个，挂到 ground 下 → 换场时随 ground 一起隐藏
      var sl = collect({ traverse: function(fn){ fn(this); single.forEach(function(m){ fn(m); }); } }, busy, null);
      sl = sl.filter(function(m){ return m !== ground; });
      res.singles = mergeList(ground, sl);
      // 推入雨隘可见性开关：合并出的散件批挂在 ground 下随它走；顶层组批留在原组里（rainObjs 已包含该组）
      window.__bakeRainStats = res;
      return res;
    }

    return { zone: zone, rain: rain, stats: function(){ return { calls:STATS.calls, groups:STATS.groups, before:STATS.before, after:STATS.after }; } };
  })();

'''
rep("  // ==================== 万象世界 WorldKit v1.0 ====================\n", BAKE + "  // ==================== 万象世界 WorldKit v1.0 ====================\n")

# 2) buildZone：建完立刻合批
rep("""      var root = new G.Group(), api = { upd:null, desc:'' };
      z.build(root, api);
      root.visible = false;
""",
"""      var root = new G.Group(), api = { upd:null, desc:'' };
      z.build(root, api);
      try { var bst = Bake.zone(root, api); if (window.console && bst) console.info('[Bake] ' + z.key + ' ' + bst.before + ' → ' + bst.after + ' draw calls'); } catch(e){ if (window.console) console.warn('[Bake.zone]', e); }
      root.visible = false;
""")

# 3) 雨隘：首帧合批 + 雨隘 bounds 缓存
rep("    var zones = [];\n    var cur = 0, inited = false, bar = null;",
    "    var zones = [];\n    var cur = 0, inited = false, bar = null;\n    var RAIN_B = { x0:-3, x1:3, z0:-31, z1:2 }, baked0 = 0;   // v4.3：常驻边界对象（原每帧 new 一个）")
rep("frame: function(dt, t){ if (!inited){ inited = true; apply(0); } var z = zones[cur];",
    "frame: function(dt, t){ if (!inited){ inited = true; apply(0); } if (!baked0){ baked0 = 1; try { Bake.rain(); } catch(e){ if (window.console) console.warn('[Bake.rain]', e); } } var z = zones[cur];")
rep("bounds: function(){ return cur === 0 ? { x0:-3, x1:3, z0:-31, z1:2 } : zones[cur].bound; },",
    "bounds: function(){ return cur === 0 ? RAIN_B : zones[cur].bound; },")

# 4) 渲染器像素比：手机竖屏封顶 1.5（桌面仍 2）
rep("""  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
  // v1.1 画质自适应：帧时间连续偏高就降像素比（低端机保帧率），余量回来再恢复
  var __pr = { cur: Math.min(devicePixelRatio || 1, 2), max: Math.min(devicePixelRatio || 1, 2), acc: 0, n: 0, cool: 0 };""",
"""  var __dprCap = Math.min(W, H) < 700 ? 1.5 : 2;   // v4.3：手机竖屏像素比封顶 1.5（像素量约 −44%），桌面仍 2
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, __dprCap));
  // v1.1 画质自适应：帧时间连续偏高就降像素比（低端机保帧率），余量回来再恢复
  var __pr = { cur: Math.min(devicePixelRatio || 1, __dprCap), max: Math.min(devicePixelRatio || 1, __dprCap), acc: 0, n: 0, cool: 0 };""")

# 5) tick 零分配：相机 lerp 复用向量
rep("  var clock = new THREE.Clock();\n  var shardN = document.getElementById('shardN');",
    "  var clock = new THREE.Clock();\n  var shardN = document.getElementById('shardN');\n  var _camV = new THREE.Vector3();   // v4.3：相机插值复用（原每帧 new 一个 Vector3）")
rep("    camera.position.lerp(new THREE.Vector3(camX, camY, camZ), Math.min(1, dt*3.4));",
    "    _camV.set(camX, camY, camZ); camera.position.lerp(_camV, Math.min(1, dt*3.4));")

# 6) tick：灯笼呼吸 / 碎片 改 for 循环（不再每帧建闭包）
rep("""    // 灯笼呼吸
    lanterns.forEach(function(L){
      var k = 0.82 + Math.sin(t*2.2 + L.seed)*0.16;
      L.light.intensity = 6.5*k;
      L.lamp.material.emissiveIntensity = 1.5*k;
    });
""",
"""    // 灯笼呼吸（v4.3：for 循环，不每帧创建闭包）
    for (var bli = 0; bli < lanterns.length; bli++){
      var L = lanterns[bli], bLk = 0.82 + Math.sin(t*2.2 + L.seed)*0.16;
      L.light.intensity = 6.5*bLk;
      L.lamp.material.emissiveIntensity = 1.5*bLk;
    }
""")
rep("""    if (World.isRain()) shards.forEach(function(s){
      if (!s.userData.alive) return;
      s.rotation.y += dt*1.6;
      s.position.y = 1.15 + Math.sin(t*1.9 + s.userData.idx)*0.16;
      var d = Math.hypot(s.position.x-player.x, s.position.z-player.z);
      if (d < 1.25 * ((window.__rolePick || 1.35) / 1.35)){
        s.userData.alive = false; s.visible = false; got++;
        shardN.textContent = got; Snd.shard();
        setBubble('判据到手：<b>第 ' + got + ' 片</b>。' + (got<3?'还差 ' + (3-got) + ' 片。':'三片拼齐——门在让。'), 4200);
        if (got >= 3 && !opened) openGate();
      }
    });
""",
"""    if (World.isRain()) for (var bsi = 0; bsi < shards.length; bsi++){
      var bs = shards[bsi];
      if (!bs.userData.alive) continue;
      bs.rotation.y += dt*1.6;
      bs.position.y = 1.15 + Math.sin(t*1.9 + bs.userData.idx)*0.16;
      var bd = Math.hypot(bs.position.x-player.x, bs.position.z-player.z);
      if (bd < 1.25 * ((window.__rolePick || 1.35) / 1.35)){
        bs.userData.alive = false; bs.visible = false; got++;
        shardN.textContent = got; Snd.shard();
        setBubble('判据到手：<b>第 ' + got + ' 片</b>。' + (got<3?'还差 ' + (3-got) + ' 片。':'三片拼齐——门在让。'), 4200);
        if (got >= 3 && !opened) openGate();
      }
    }
""")

# 7) 2D 立绘模式跳过 3D 主角骨架 animate（hero.visible=false 时那 ~140 个网格算了也看不见）
rep("""    DaoChar.animate(dt, {mode:heroMode, phase:anim.phase, t:t, speed:player.speed,
                         running:running, pulse:anim.pulse, tilt:anim.tilt, atkPhase:pstat.atkT < 0 ? 0 : Math.min(1, pstat.atkT/pstat.atkDur)}, anim.fx);
    var use2D = window.__use2D !== false;
""",
"""    var use2D = window.__use2D !== false;
    if (!use2D) DaoChar.animate(dt, {mode:heroMode, phase:anim.phase, t:t, speed:player.speed,
                         running:running, pulse:anim.pulse, tilt:anim.tilt, atkPhase:pstat.atkT < 0 ? 0 : Math.min(1, pstat.atkT/pstat.atkDur)}, anim.fx);   // v4.3：2D 立绘模式下 3D 骨架不可见，跳过每帧姿态计算
""")

# 8) 标题
rep('<title>道 · 万象世界 v4.2（形象优化 · 立绘原画直出+软边落影跟随 ·',
    '<title>道 · 万象世界 v4.3（程序优化 · 静态合批/零分配帧/2D跳过3D骨架/材质缓存1500/手机像素比1.5 · 形象优化 · 立绘原画直出+软边落影跟随 ·')

io.open(S + '万象世界_v43.html', 'w', encoding='utf-8').write(s)
io.open(S + '万象世界.html', 'w', encoding='utf-8').write(s)
b = s.encode('utf-8'); print('v43', len(b), hashlib.md5(b).hexdigest())
for k in ['静态合批器 Bake', 'Bake.zone(root, api)', 'Bake.rain()', 'RAIN_B', '_camV', '__dprCap', 'if (!use2D) DaoChar.animate', '__mcn < 1500']:
    print(' ', k, s.count(k))