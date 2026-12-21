# -*- coding: utf-8 -*-
# v4.4 专业化：读 v43 →
#   ① 性能遥测 Perf：每帧记录帧间隔/逻辑耗时/渲染耗时（环形缓冲 180 帧），按 P 出性能面板（FPS/p95/逻辑/渲染/DRAW/TRI/GEO/TEX/PROG/HEAP + 帧时间曲线），__dao.Perf.report() 供判据脚本读取
#   ② 角色 rig 刚体段合批 Bake.rig*：怪物（MonKit 五怪）/ Life 物种与行人（学生·丧尸等）/ 故事 NPC 与信物 / 场景用品（Props）
#      —— 同父节点 + 同材质 + 自身局部位姿在各采样状态里不变 → 合并成 1 个网格；被 rig 字段引用或采样中在动的节点单独排除
#   ③ 标题 v4.4
import io, hashlib
S = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
s = io.open(S + '万象世界_v43.html', encoding='utf-8').read()

def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:110])
    s = s.replace(old, new)

# ============ 1) Bake：追加 rig 刚体段合批 ============
RIG = r'''
    // ---------- v4.4：角色 rig 刚体段合批 ----------
    // 同一父节点下、同材质、自身局部位姿在若干采样状态下都不变的网格 = 刚体段 → 合并成 1 个网格（挂在同一父节点下）。
    // 被 rig 对象字段直接引用的节点（眼睛/水滴/尾巴/道具/武器…）一律保护起来，单独驱动的节点不会被并进去。
    function collectRefs(x, out, depth){
      if (!x || depth > 4) return;
      if (x.isObject3D){ out[x.id] = 1; return; }
      if (x.isMaterial || x.isBufferGeometry || x.isTexture) return;
      if (Object.prototype.toString.call(x) === '[object Array]'){ for (var i = 0; i < x.length; i++) collectRefs(x[i], out, depth + 1); return; }
      if (typeof x === 'object'){ for (var k in x){ if (k === 'root' && depth > 0) continue; collectRefs(x[k], out, depth + 1); } }
    }
    function rigBake(root, sims, protect, after){
      if (!root) return null;
      var objs = [], mats = [], seen = {};
      root.traverse(function(o){
        if (!o.isObject3D) return;
        objs.push(o);
        if (o.isMesh && o.material && !Array.isArray(o.material) && !seen[o.material.uuid]){ seen[o.material.uuid] = 1; mats.push(o.material); }
      });
      var dyn = {}, badMats = {};
      if (protect) for (var pid in protect) dyn[pid] = 1;
      function snapO(){
        var a = new Float32Array(objs.length * 17);
        for (var i = 0; i < objs.length; i++){ var e = objs[i].matrix.elements, b = i * 17;
          a[b]=e[0]; a[b+1]=e[1]; a[b+2]=e[2]; a[b+3]=e[3]; a[b+4]=e[4]; a[b+5]=e[5]; a[b+6]=e[6]; a[b+7]=e[7]; a[b+8]=e[8];
          a[b+9]=e[9]; a[b+10]=e[10]; a[b+11]=e[11]; a[b+12]=e[12]; a[b+13]=e[13]; a[b+14]=e[14]; a[b+15]=e[15]; a[b+16]=objs[i].visible ? 1 : 0; }
        return a;
      }
      function msnap(m){ return [m.emissiveIntensity, m.opacity, m.color ? m.color.getHex() : 0, m.emissive ? m.emissive.getHex() : 0, m.transparent ? 1 : 0, m.visible === false ? 1 : 0]; }
      if (sims && sims.length){
        root.updateMatrixWorld(true);
        var base = snapO(), mbase = mats.map(msnap);
        for (var ss = 0; ss < sims.length; ss++){
          try { sims[ss](); } catch(e){}
          root.updateMatrixWorld(true);
          var cur = snapO();
          for (var j = 0; j < objs.length; j++){
            if (dyn[objs[j].id]) continue;
            var b = j * 17;
            for (var q = 0; q < 17; q++){ if (Math.abs(cur[b+q] - base[b+q]) > 1e-6){ dyn[objs[j].id] = 1; break; } }
          }
          for (var j2 = 0; j2 < mats.length; j2++){
            var cm = msnap(mats[j2]), mb = mbase[j2];
            for (var q2 = 0; q2 < cm.length; q2++){ if (cm[q2] !== mb[q2]){ badMats[mats[j2].uuid] = 1; break; } }
          }
        }
      }
      var before = 0, merged = 0;
      for (var k = 0; k < objs.length; k++){
        var P = objs[k]; if (!P.children || !P.children.length) continue;
        var list = [];
        for (var c = 0; c < P.children.length; c++){
          var ch = P.children[c];
          if (dyn[ch.id]) continue;
          if (ch.material && !Array.isArray(ch.material) && badMats[ch.material.uuid]) continue;
          if (!geoOK(ch)) continue;
          list.push(ch); before++;
        }
        if (list.length >= 2){ var st = mergeList(P, list); if (st) merged += (st.before - st.after); }
      }
      if (after){ try { after(); } catch(e){} }
      return { before: before, merged: merged };
    }
    // 怪物（DaoFig 五怪）：按 待机/追击/前摇/攻击/受击 五种状态各拨一遍，看哪些节点在动
    function rigMonster(rig, kind, seed){
      if (!rig || !rig.root) return null;
      var protect = {}; collectRefs(rig, protect, 0);
      var sims = [], states = [['idle', 0.3, 0.9], ['chase', 0.6, 1.4], ['pre', 0.2, 2.2], ['attack', 0.55, 0.8], ['hit', 0.1, 1.1]];
      for (var i = 0; i < states.length; i++){ (function(st, ph, tt){
        sims.push(function(){ MonKit.animate(rig, 0.06, { state: st, phase: ph, seed: seed || 0, kind: kind, atkPhase: ph, speed: 3.0, t: tt }, tt); });
      })(states[i][0], states[i][1], states[i][2]); }
      var J0 = rig.J ? Object.assign({}, rig.J) : null;   // 模拟前的姿态缓存：结束后精确还原（dt=0 → k=0 → 只把 J0 写回骨骼）
      var st2 = rigBake(rig.root, sims, protect, function(){ try { rig.J = J0; MonKit.animate(rig, 0, { state: 'idle', phase: 0, seed: seed || 0, kind: kind, speed: 0, t: 0 }, 0); } catch(e){} });
      if (st2 && window.console) console.info('[Bake.rigMonster] ' + (kind || '?') + ' 可合 ' + st2.before + ' → 并掉 ' + st2.merged);
      return st2;
    }
    // 物种 / 行人（学生、行人、丧尸、精灵、鹿、兔、龙…）：rig 对象字段 + root.userData.walk 引用的节点全部保护，其余按父+材质合并
    function rigLife(rig){
      if (!rig || !rig.root) return null;
      var protect = {}; collectRefs(rig, protect, 0);
      if (rig.root.userData && rig.root.userData.walk) collectRefs(rig.root.userData.walk, protect, 0);
      var st2 = rigBake(rig.root, null, protect, null);
      if (st2 && window.console) console.info('[Bake.rigLife] ' + (rig.kind || '?') + ' 可合 ' + st2.before + ' → 并掉 ' + st2.merged);
      return st2;
    }
    // 故事 NPC：呼吸（root.y）/ 转头（head.y）/ 道具摆（prop.z）
    function rigStory(rig){
      if (!rig || !rig.root) return null;
      var protect = {}; collectRefs(rig, protect, 0);
      var sims = [
        function(){ rig.root.position.y = 0.02; rig.head.rotation.y = 0.25; if (rig.prop) rig.prop.rotation.z = 0.08; },
        function(){ rig.root.position.y = 0.00; rig.head.rotation.y = -0.25; if (rig.prop) rig.prop.rotation.z = -0.08; }
      ];
      return rigBake(rig.root, sims, protect, function(){ rig.root.position.y = 0; rig.head.rotation.y = 0; if (rig.prop) rig.prop.rotation.z = 0; });
    }
    // 整体刚性（信物 / 用品）：只有 root 自己转，整棵子树可合；protectList 里的节点（如石磨转盘）单独保护
    function rigStatic(root, protectList){
      if (!root) return null;
      var protect = {}; if (protectList) for (var i = 0; i < protectList.length; i++) if (protectList[i] && protectList[i].isObject3D) protect[protectList[i].id] = 1;
      return rigBake(root, null, protect, null);
    }
    // 行人 / 学生（person() 生成）：userData.walk 里的 腿/臂/头 是转动轴（walkSwing 驱动），单独保护；其余按父+材质合批
    function rigWalk(g){
      if (!g) return null;
      var protect = {};
      collectRefs(g.userData && g.userData.walk ? g.userData.walk : null, protect, 0);
      var st2 = rigBake(g, null, protect, null);
      if (st2 && window.console) console.info('[Bake.rigWalk] 可合 ' + st2.before + ' → 并掉 ' + st2.merged);
      return st2;
    }

'''
rep("    return { zone: zone, rain: rain, stats: function(){ return { calls:STATS.calls, groups:STATS.groups, before:STATS.before, after:STATS.after }; } };\n  })();\n",
    RIG + "    return { zone: zone, rain: rain, rigMonster: rigMonster, rigLife: rigLife, rigStory: rigStory, rigStatic: rigStatic, rigWalk: rigWalk, stats: function(){ return { calls:STATS.calls, groups:STATS.groups, before:STATS.before, after:STATS.after }; } };\n  })();\n" +
    "  // v4.4：Bake 定义时 5 只怪物的 rig 已在前面生成（MonKit 先于 Bake），此处补做刚体段合批\n" +
    "  try { for (var __mi = 0; __mi < monsters.length; __mi++){ var __m = monsters[__mi]; Bake.rigMonster(__m.rig, __m.kind, __m.seed); } } catch(e){ if (window.console) console.warn('[Bake.rigMonster]', e); }\n")

# 钩子：Life 物种 / 行人 / 丧尸
rep("        g.add(rig.root);\n        live[key].push({",
    "        g.add(rig.root);\n        try { Bake.rigLife(rig); } catch(e){ if (window.console) console.warn('[Bake.rigLife]', e); }\n        live[key].push({")

# 钩子：故事 NPC / 信物
rep("      npcs[zi].add(rig.root); actors.push({ zi:zi, rig:rig, ph:Math.random() * 6 });\n",
    "      npcs[zi].add(rig.root); actors.push({ zi:zi, rig:rig, ph:Math.random() * 6 });\n      try { Bake.rigStory(rig); } catch(e){ if (window.console) console.warn('[Bake.rigStory]', e); }\n")
rep("      ensure(zi); var root = relicMesh(kind); root.position.set(x, 1.05, z); relics[zi].add(root);\n",
    "      ensure(zi); var root = relicMesh(kind); root.position.set(x, 1.05, z); relics[zi].add(root);\n      try { Bake.rigStatic(root); } catch(e){ if (window.console) console.warn('[Bake.rigStatic]', e); }\n")

# 钩子：Props 用品（石磨转盘单独保护）
rep("      if (o.userData.spin) mills.push(o);\n    });\n",
    "      if (o.userData.spin) mills.push(o);\n      try { Bake.rigStatic(o, o.userData.spin ? [o.userData.spin] : null); } catch(e){ if (window.console) console.warn('[Bake.rigStatic]', e); }\n    });\n")

# 钩子：城镇行人 / 高楼大厦行人 / 学校学生（person() 生成，walk 节点保护）
rep("        peds.push({ g: p, dir: dir, sp: rnd(0.9, 1.7), ph: rnd(0, 6) });\n",
    "        peds.push({ g: p, dir: dir, sp: rnd(0.9, 1.7), ph: rnd(0, 6) });\n        try { Bake.rigWalk(p); } catch(e){ if (window.console) console.warn('[Bake.rigWalk]', e); }\n")
rep("        peds.push(st);\n",
    "        peds.push(st);\n        try { Bake.rigWalk(pgr); } catch(e){ if (window.console) console.warn('[Bake.rigWalk]', e); }\n")
rep("        stus.push({ g: s2, a: i / 6 * 6.28 });\n",
    "        stus.push({ g: s2, a: i / 6 * 6.28 });\n        try { Bake.rigWalk(s2); } catch(e){ if (window.console) console.warn('[Bake.rigWalk]', e); }\n")

# ============ 2) 性能遥测 Perf + 面板 ============
PERF = r'''  // ---------- 循环 ----------
  // ==================== 性能遥测 Perf v1（v4.4 专业化）====================
  // 每帧记录：帧间隔(ms) / 逻辑耗时(ms) / 渲染耗时(ms)，环形缓冲 180 帧；派生 FPS、p50、p95、峰值。
  // 面板：按 P（或 __dao.Perf.toggle()）显示/隐藏；判据脚本读 __dao.Perf.report()。
  var Perf = (function(){
    var N = 180, i = 0, n = 0;
    var fms = new Float32Array(N), lms = new Float32Array(N), rms = new Float32Array(N);
    var lastTs = 0, el = null, cv = null, cx = null, txt = null, on = false, uiT = 0;
    function pct(sorted, p){ var k = Math.min(sorted.length - 1, Math.max(0, Math.round((sorted.length - 1) * p))); return sorted[k]; }
    function stat(){
      if (!n) return null;
      var a = [], l = 0, r = 0, sm = 0;
      for (var j = 0; j < n; j++){ var idx = (i - 1 - j + N) % N; a.push(fms[idx]); sm += fms[idx]; l += lms[idx]; r += rms[idx]; }
      a.sort(function(x, y){ return x - y; });
      var info = { calls: 0, tris: 0, geos: 0, tex: 0, progs: 0 };
      try { var inf = renderer.info; info.calls = inf.render.calls; info.tris = inf.render.triangles; info.geos = inf.memory.geometries; info.tex = inf.memory.textures; info.progs = inf.programs ? inf.programs.length : 0; } catch(e){}
      var heap = (window.performance && performance.memory) ? Math.round(performance.memory.usedJSHeapSize / 1048576) : -1;
      return { fps: 1000 / (sm / n), frameAvg: sm / n, frameP50: pct(a, 0.5), frameP95: pct(a, 0.95), frameMax: a[a.length - 1],
               logicAvg: l / n, renderAvg: r / n, calls: info.calls, tris: info.tris, geos: info.geos, tex: info.tex, progs: info.progs, heapMB: heap, window: n };
    }
    function frame(ts, t0, t1, t2){
      var wall = 0;
      if (ts != null && lastTs) wall = ts - lastTs;
      if (!(wall > 0) || wall > 3000) wall = t2 - t0;
      if (ts != null) lastTs = ts;
      fms[i] = wall; lms[i] = t1 - t0; rms[i] = t2 - t1; i = (i + 1) % N; if (n < N) n++;
      if (on && t2 - uiT > 200){ uiT = t2; draw(); }
    }
    function ensure(){
      if (el) return;
      el = document.createElement('div'); el.id = 'perfPanel';
      el.innerHTML = '<div class="pp-hd">性能 · PERF<span>P 开关</span></div><div class="pp-num"></div><canvas width="260" height="44"></canvas>';
      document.body.appendChild(el);
      txt = el.querySelector('.pp-num'); cv = el.querySelector('canvas'); cx = cv.getContext('2d');
    }
    function draw(){
      var st = stat(); if (!st || !cx) return;
      txt.innerHTML = '<div>FPS <b>' + st.fps.toFixed(1) + '</b> · 帧 <b>' + st.frameAvg.toFixed(1) + 'ms</b> <i>p95 ' + st.frameP95.toFixed(1) + ' / 峰 ' + st.frameMax.toFixed(1) + '</i></div>' +
        '<div>逻辑 <b>' + st.logicAvg.toFixed(2) + 'ms</b> · 渲染 <b>' + st.renderAvg.toFixed(1) + 'ms</b></div>' +
        '<div>DRAW <b>' + st.calls + '</b> · TRI <b>' + st.tris.toLocaleString() + '</b></div>' +
        '<div>GEO ' + st.geos + ' · TEX ' + st.tex + ' · PROG ' + st.progs + (st.heapMB >= 0 ? ' · HEAP ' + st.heapMB + 'MB' : '') + '</div>';
      var w = cv.width, h = cv.height, maxMs = 33.4;
      cx.fillStyle = 'rgba(255,255,255,0.04)'; cx.fillRect(0, 0, w, h);
      var y16 = h - Math.min(1, 16.7 / maxMs) * h;
      cx.strokeStyle = 'rgba(224,184,90,0.40)'; cx.lineWidth = 1; cx.beginPath(); cx.moveTo(0, y16 + 0.5); cx.lineTo(w, y16 + 0.5); cx.stroke();
      var bw = w / N;
      for (var j = 0; j < n; j++){
        var v = fms[(i - n + j + N) % N], bh = Math.max(1, Math.min(1, v / maxMs) * h);
        cx.fillStyle = v <= 17.5 ? 'rgba(120,220,170,0.85)' : (v <= 25 ? 'rgba(240,200,110,0.92)' : 'rgba(255,120,100,0.92)');
        cx.fillRect(j * bw, h - bh, Math.max(1, bw - 0.4), bh);
      }
    }
    function toggle(){ ensure(); on = !on; el.className = on ? 'on' : ''; if (on) draw(); return on; }
    addEventListener('keydown', function(e){ if (e.key === 'p' || e.key === 'P'){ if (!e.ctrlKey && !e.metaKey && !e.altKey) toggle(); } });
    return { frame: frame, stat: stat, toggle: toggle, on: function(){ return on; } };
  })();
  // v4.4：把遥测接口挂到 window.__dao.Perf（必须在 Perf 定义之后，否则 TDZ 报错）
  if (window.__dao && window.__dao.Perf){ window.__dao.Perf.report = function(){ return Perf.stat(); }; window.__dao.Perf.toggle = Perf.toggle; window.__dao.Perf.on = Perf.on; }

'''
rep("  // ---------- 循环 ----------\n", PERF)

rep("  function tick(){\n    var dt = Math.min(clock.getDelta(), 0.05), t = clock.elapsedTime;",
    "  function tick(ts){\n    var __pt0 = performance.now();   // v4.4 性能遥测：逻辑起点\n    var dt = Math.min(clock.getDelta(), 0.05), t = clock.elapsedTime;")

rep("    adaptQuality(dt);\n    renderer.render(scene, camera);\n    requestAnimationFrame(tick);\n  }\n",
    "    adaptQuality(dt);\n    var __pt1 = performance.now();   // v4.4 性能遥测：渲染起点\n    renderer.render(scene, camera);\n    Perf.frame(ts, __pt0, __pt1, performance.now());\n    requestAnimationFrame(tick);\n  }\n")


# ============ 3) 样式 ui-v44 ============
CSS = '''<style id="ui-v44">
/* v4.4 专业化 · 性能面板（P 键开关，默认隐藏，不影响 HUD） */
#perfPanel{position:fixed;left:12px;top:228px;z-index:60;display:none;width:284px;padding:9px 12px 10px;border-radius:12px;
  background:rgba(8,12,18,.84);border:1px solid rgba(224,184,90,.42);backdrop-filter:blur(6px);
  font:11px/1.55 ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono",monospace;color:#cfe3dc;pointer-events:none;
  box-shadow:0 6px 22px rgba(0,0,0,.45)}
#perfPanel.on{display:block}
#perfPanel .pp-hd{display:flex;justify-content:space-between;color:#e0b85a;font-size:11px;letter-spacing:.10em;margin-bottom:4px}
#perfPanel .pp-hd span{color:#7d8f95;letter-spacing:0}
#perfPanel .pp-num b{color:#f2e6c8;font-weight:600}
#perfPanel .pp-num i{color:#7d8f95;font-style:normal}
#perfPanel canvas{display:block;width:260px;height:44px;margin-top:6px;border-radius:6px;background:rgba(255,255,255,.03)}
@media (max-width:900px){#perfPanel{left:8px;top:auto;bottom:128px;width:208px;font-size:10px}#perfPanel canvas{width:184px;height:40px}}
</style>
'''
rep("</head>\n", CSS + "</head>\n")

# 标题
rep('<title>道 · 万象世界 v4.3（程序优化 ·', '<title>道 · 万象世界 v4.4（专业化 · 性能遥测面板Perf/角色rig刚体段合批/性能预算门禁 · 程序优化 ·')

io.open(S + '万象世界_v44.html', 'w', encoding='utf-8').write(s)
io.open(S + '万象世界.html', 'w', encoding='utf-8').write(s)
b = s.encode('utf-8'); print('v44', len(b), hashlib.md5(b).hexdigest())
for k in ['function rigBake(', 'function rigMonster(', 'function rigWalk(', 'Bake.rigWalk(p);', 'Bake.rigWalk(pgr);', 'Bake.rigWalk(s2);', 'function rigLife(', 'function rigStory(', 'function rigStatic(', 'Bake.rigMonster(__m.rig, __m.kind, __m.seed)', 'Bake.rigLife(rig)', 'Bake.rigStory(rig)', 'Bake.rigStatic(root)', 'Bake.rigStatic(o, o.userData.spin', 'var Perf = (function(){', 'Perf.frame(ts, __pt0, __pt1, performance.now())', 'id="perfPanel"', 'ui-v44', 'window.__dao.Perf.report = function']:
    print(' ', k, s.count(k))