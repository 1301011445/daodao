# -*- coding: utf-8 -*-
# v4.0 构建（2026-12-22）：读 v39 → 注入「四时 Seasons」并重写 tree() 支持冬枝/春花/雪盖 → 写 v40
import io, os, hashlib
D = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(D, '万象世界_v39.html')
dst = os.path.join(D, '万象世界_v40.html')
s = io.open(src, encoding='utf-8').read()

# ---------- 1. 重写 tree()：树归组，带冬枝/春花/雪盖元数据 ----------
OLD_TREE = """    function tree(parent, x, z, h, c1, c2){
      put(parent, new G.CylinderGeometry(0.14, 0.22, h * 0.42, 6), mat(0x5a4530), x, h * 0.21, z);
      put(parent, new G.SphereGeometry(h * 0.3, 8, 6), mat(c1 || 0x3f7a4a), x, h * 0.62, z);
      put(parent, new G.SphereGeometry(h * 0.22, 8, 6), mat(c2 || 0x4f8f55), x + h * 0.16, h * 0.78, z - h * 0.06);
    }"""
NEW_TREE = r"""    function tree(parent, x, z, h, c1, c2){
      // v4.0 四时：树成组，挂冬枝 / 春花 / 积雪盖，由 Seasons 按季节开关
      var tg = new G.Group(); tg.position.set(x, 0, z); parent.add(tg);
      put(tg, new G.CylinderGeometry(0.14, 0.22, h * 0.42, 6), mat(0x5a4530), 0, h * 0.21, 0);
      var ca = put(tg, new G.SphereGeometry(h * 0.3, 8, 6), mat(c1 || 0x3f7a4a), 0, h * 0.62, 0);
      var cb = put(tg, new G.SphereGeometry(h * 0.22, 8, 6), mat(c2 || 0x4f8f55), h * 0.16, h * 0.78, -h * 0.06);
      var br = new G.Group(); br.visible = false; tg.add(br);
      var bm = mat(0x4a3b30), sm = mat(0xf2f6fa), up = new G.Vector3(0, 1, 0);
      function limb(from, dir, len, r0, r1, snowTip){
        var d = dir.clone().normalize(), me = new G.Mesh(new G.CylinderGeometry(r1, r0, len, 5), bm);
        me.position.copy(from).addScaledVector(d, len * 0.5); me.quaternion.setFromUnitVectors(up, d); br.add(me);
        if (snowTip){
          var sn = new G.Mesh(new G.SphereGeometry(r1 * 2.6, 6, 4), sm);
          sn.position.copy(from).addScaledVector(d, len * 0.96); sn.scale.set(1.25, 0.6, 1.25); br.add(sn);
        }
        return from.clone().addScaledVector(d, len);
      }
      for (var bi = 0; bi < 7; bi++){
        var ba = bi / 7 * 6.2832 + x * 0.37 + z * 0.21, bt = 0.42 + (bi % 3) * 0.16;
        var bd = new G.Vector3(Math.sin(bt) * Math.cos(ba), Math.cos(bt), Math.sin(bt) * Math.sin(ba));
        var b0 = new G.Vector3(Math.cos(ba) * 0.08, h * 0.40, Math.sin(ba) * 0.08);
        var b1 = limb(b0, bd, h * (0.34 + (bi % 2) * 0.10), 0.055 + h * 0.008, 0.022, bi % 2 === 0);
        var bd2 = new G.Vector3(bd.x + Math.cos(ba) * 0.5, bd.y + 0.35, bd.z + Math.sin(ba) * 0.5).normalize();
        limb(b1, bd2, h * 0.20, 0.024, 0.012, false);
      }
      var fl = new G.Group(); fl.visible = false; tg.add(fl);
      var fcols = [0xf7b3c9, 0xfff0f4, 0xfad0dc];
      for (var fi = 0; fi < 16; fi++){
        var fa = fi * 2.399 + x * 0.7, el = -0.28 + (fi % 6) * 0.34, rr2 = h * 0.312;
        var px2 = Math.cos(fa) * Math.cos(el) * rr2, py2 = h * 0.62 + Math.sin(el) * rr2, pz2 = Math.sin(fa) * Math.cos(el) * rr2;
        var fm = put(fl, new G.SphereGeometry(h * 0.058, 6, 5), mat(fcols[fi % 3]), px2, py2, pz2);
        fm.scale.set(1, 0.85, 1);
      }
      var snow = new G.Mesh(new G.SphereGeometry(h * 0.245, 8, 5, 0, 6.2832, 0, 1.15), sm);
      snow.position.set(0.05 * h, h * 0.775, -0.04 * h); snow.scale.set(1.12, 0.5, 1.02); snow.visible = false; tg.add(snow);
      tg.userData.tree = { ca:ca, cb:cb, br:br, fl:fl, snow:snow, s0:1,
        dec:(Math.abs(Math.sin(x * 12.9898 + z * 78.233)) < 0.56),
        flower:(Math.abs(Math.sin(x * 3.7 + z * 9.1)) < 0.995), ph:(x * 0.7 + z * 0.3) };
      return tg;
    }"""
assert s.count(OLD_TREE) == 1
s = s.replace(OLD_TREE, NEW_TREE, 1)

# ---------- 2. Amb 返回接口追加 style()：按季节改当前场景的氛围粒子 ----------
OLD_AMB_RET = "return { update:update, setZone:setZone, flash:flash, cur:function(){ return cur; }, count:function(k){ return k ? (DEFS[k] ? DEFS[k].n : 0) : Object.keys(DEFS).length; } };"
NEW_AMB_RET = "return { update:update, setZone:setZone, flash:flash, cur:function(){ return cur; }, count:function(k){ return k ? (DEFS[k] ? DEFS[k].n : 0) : Object.keys(DEFS).length; }, style:function(st){ var o = data[cur]; if (!o) return { n:0 }; var d = o.d; if (st.c != null) o.pts.material.color.setHex(st.c); if (st.s != null) o.pts.material.size = st.s; if (st.op != null) o.pts.material.opacity = st.op; if (st.mode) d.mode = st.mode; if (st.sp != null) d.sp = st.sp; var baseN = DEFS[cur] ? DEFS[cur].n : 0; var n = Math.max(1, Math.min(baseN, Math.round(baseN * (st.k == null ? 1 : st.k)))); o.pts.geometry.setDrawRange(0, n); return { n:n, mode:d.mode }; } };"
assert s.count(OLD_AMB_RET) == 1
s = s.replace(OLD_AMB_RET, NEW_AMB_RET, 1)

# ---------- 3. 注入 Seasons 模块（放在 状态 之前） ----------
SEASONS = r"""
// ==================== 四时 Seasons v1.0（v4.0）：春夏秋冬 · 会变的场景 ====================
// 春：新绿+桃花瓣；夏：浓荫+碧空+流萤；秋：红叶银杏+金风落叶；冬：雪地/雪顶/光枝+飞雪
var Seasons = (function(){
  var G = THREE;
  var ORDER = ['spring','summer','autumn','winter'];
  var INFO = {
    spring:{ n:'春', tip:'桃李初开，新绿满枝' },
    summer:{ n:'夏', tip:'浓荫蝉鸣，碧天流萤' },
    autumn:{ n:'秋', tip:'金风玉露，层林尽染' },
    winter:{ n:'冬', tip:'朔风飞雪，千山白头' }
  };
  // 基色 → [春, 夏, 秋, 冬]
  var PAL = {
    0x44573f:[0x5d7a4a,0x3f5a37,0x8a7a4a,0xdfe7ee],   // 山川地表
    0x4f6b44:[0x6a8a50,0x46643c,0x8f7f4d,0xe3ebf1],   // 溪流地表
    0x566f48:[0x6f8f52,0x4a6a3e,0x94824e,0xe3ebf1],   // 河流地表
    0x6d8a4e:[0x86a85a,0x5f8542,0xb39a52,0xe8eef2],   // 乡道地表
    0x7f8f78:[0x86a06a,0x6a8a5c,0xa89a62,0xe6ecf0],   // 学校地表
    0x4f8a52:[0x6fae5a,0x3f8546,0xb59a55,0xe6ecf1],   // 学校操场草坪
    0x4c6a44:[0x6c8c4e,0x45643b,0x96854e,0xe4ebf0],   // 祠堂草坪
    0x5e9a5c:[0x7ab262,0x4f8e50,0xc0a050,0xe4ebf0],   // 浮岛草地
    0x4a5f42:[0x5f7a4a,0x405838,0x7d6a44,0xc9d4dc],   // 山脚
    0x4c6053:[0x5e7563,0x445a4c,0x7a6b55,0xb8c6d2],   // 山体
    0x3e5347:[0x4e6657,0x36493f,0x5f5648,0x9fb1c2],   // 山体
    0x2f5a3c:[0x58a35a,0x1f5a30,0xa8402a,0x2c5340],   // 山林树·外
    0x3a6b47:[0x74ad5f,0x2b6a3c,0xc9742e,0x335c46],   // 山林树·内
    0x3f7a4a:[0x7ab85e,0x2f7a3c,0xd08a2a,0x356046],   // 通用树·外
    0x4f8f55:[0x97cc6c,0x3f9148,0xe0b03b,0x3d6b4c],   // 通用树·内
    0x3f6b45:[0x6fae5a,0x2c6b3c,0xb5522e,0x2f5a44],   // 祠堂古榕·外
    0x4f7f52:[0x8cc46a,0x3c8548,0xd89a36,0x3a664c],   // 祠堂古榕·内
    0x2f7a4a:[0x3f9a58,0x2a8a4a,0x4a8a52,0x3a7a50],   // 海棕榈叶
    0x4d8a52:[0x6aae62,0x3f8a4a,0xc09a48,0x3a6a4a],   // 溪畔灌木外
    0x5c9a5e:[0x86c070,0x4f9a52,0xd0aa50,0xe4ebf0],   // 溪畔灌木内
    0x6f8f4a:[0x8fae5a,0x5f8a42,0xc9a558,0xdde6ea],   // 芦苇
    0x8f7a45:[0x7fae4e,0x4f9a3e,0xd9b04a,0xe1e9ee],   // 田块
    0x7f9146:[0x8cb85a,0x5aa544,0xe0b84c,0xe1e9ee],
    0x9a7a45:[0x86b252,0x55a040,0xcf9a3e,0xdfe7ec],
    0x7c9448:[0x80b054,0x4f9a40,0xd8a846,0xe0e8ed],
    0xd9c08a:[0xd9c08a,0xd9c08a,0xd6bd88,0xe9e7e2],   // 沙滩
    0x5a4530:[0x5a4530,0x5a4530,0x5a4530,0x4b4037],   // 树干
    0x7a5a3a:[0x7a5a3a,0x7a5a3a,0x7a5a3a,0x6a5540],   // 棕榈干
    0x7a4b3a:[0x7a4b3a,0x724436,0x7a4b3a,0xe3ebf2],   // 乡道/河岸屋顶（冬覆雪）
    0x2f343a:[0x2f343a,0x2c3136,0x2f343a,0xdfe7ee],   // 祠堂屋顶（冬覆雪）
    0x3a4047:[0x3a4047,0x363c42,0x3a4047,0xd2dbe4]
  };
  var PALKEYS = Object.keys(PAL).map(Number), PALC = PALKEYS.map(function(h){ return new G.Color(h); });
  // 季节氛围粒子
  var SA = {
    spring:{ c:0xffc2d6, s:0.17, op:0.90, mode:'fall',  sp:0.46, k:1.00 },
    summer:{ c:0xfff1a0, s:0.15, op:0.95, mode:'float', sp:0.30, k:0.55 },
    autumn:{ c:0xffb24a, s:0.22, op:0.90, mode:'fall',  sp:0.62, k:1.15 },
    winter:{ c:0xffffff, s:0.20, op:0.92, mode:'fall',  sp:0.40, k:1.30 }
  };
  // 每季天空/雾/灯参数
  var SKY = {
    spring:{ top:[0.010,1.10,1.03,null,0], bot:[0.008,1.06,1.08,0xfff1e4,0.10], fog:[1.0,0xf4ecdc,0.22], fogD:1.12, amb:[0xfff3e6,0.22], ambI:1.03, moon:[0xfff1dc,0.5], moonI:1.02, rim:[0xffc8a0,0.4], rimI:1.00, sun:[0,0.4,0] },
    summer:{ top:[-0.012,1.28,0.90,null,0], bot:[0,1.12,1.0,0xd8ecfa,0.10], fog:[1.0,0xc2e2f7,0.25], fogD:0.86, amb:[0xeaf6ff,0.28], ambI:1.09, moon:[0xfff6e0,0.6], moonI:1.14, rim:[0xbfe0ff,0.3], rimI:1.08, sun:[1.0,2.5,-0.5] },
    autumn:{ top:[0.008,1.02,0.94,null,0], bot:[0,1.05,1.0,0xffd7a0,0.32], fog:[0.92,0xf0d6b0,0.34], fogD:0.88, amb:[0xffe9cf,0.34], ambI:0.99, moon:[0xffd9a6,0.65], moonI:0.95, rim:[0xff9e58,0.7], rimI:1.30, sun:[-1.6,-1.8,0.4] },
    winter:{ top:[0,0.40,1.06,0xdfe9f3,0.35], bot:[0,0.35,1.05,0xdbe4ed,0.46], fog:[0.45,0xd8e2ec,0.5], fogD:1.32, amb:[0xdde8f5,0.5], ambI:0.93, moon:[0xd9e6f8,0.7], moonI:0.78, rim:[0xbcd6ee,0.6], rimI:1.10, sun:[-2.5,-3.8,1.2] },
    night: { spring:{ sky:[1.04,1.04], amb:[0xdfe6f5,0.10], moonI:1.03, fogD:1.0 }, summer:{ sky:[1.10,1.05], amb:[0xe6f0ff,0.12], moonI:1.08, fogD:0.95 }, autumn:{ sky:[0.95,1.0], amb:[0xffd9b0,0.18], moonI:0.98, fogD:1.0 }, winter:{ sky:[0.62,0.94], amb:[0xd7e4f5,0.28], moonI:0.92, fogD:1.15 } }
  };
  var season = 'spring', auto = true, curKey = '', recs = [], tw = null, barEl = null;
  var zb = {}, treesByKey = {}, snowGroups = {};
  function c01(v){ return Math.max(0, Math.min(1, v)); }
  function sm(k){ return k * k * (3 - 2 * k); }
  function autoSeason(){ var m = new Date().getMonth() + 1; return (m >= 3 && m <= 5) ? 'spring' : (m >= 6 && m <= 8) ? 'summer' : (m >= 9 && m <= 11) ? 'autumn' : 'winter'; }
  function tr(c, dh, ds, dl, mixHex, mixK){
    var c2 = c.clone(), h = {}; c2.getHSL(h);
    c2.setHSL((h.h + dh + 1) % 1, c01(h.s * ds), c01(h.l * dl));
    if (mixHex != null && mixK) c2.lerp(new G.Color(mixHex), mixK);
    return c2;
  }
  var PHEX = {}; PALKEYS.forEach(function(h){ PHEX[h.toString(16)] = h; });
  function matchBase(col){
    var hx = col.getHexString(), e = PHEX[hx]; if (e !== undefined) return e;
    for (var i = 0; i < PALC.length; i++){ var p = PALC[i];
      if (Math.abs(col.r - p.r) < 0.0035 && Math.abs(col.g - p.g) < 0.0035 && Math.abs(col.b - p.b) < 0.0035) return PALKEYS[i]; }
    return null;
  }
  // —— 材质登记（全局共享材质只登一次） ——
  function scan(){
    scene.traverse(function(o){
      if (!o.isMesh || !o.material) return;
      var ms = Array.isArray(o.material) ? o.material : [o.material];
      for (var k = 0; k < ms.length; k++){ var m = ms[k]; if (!m || !m.color || m.userData.__sb !== undefined) continue;
        var hx = matchBase(m.color); if (hx == null) continue;
        m.userData.__sb = hx; recs.push({ m:m, base:hx, water:false, from:m.color.clone(), to:m.color.clone() });
      }
    });
    scene.traverse(function(o){
      if (!o.isMesh || !o.material || !o.userData || !o.userData.shimmer || o.userData.__swb !== undefined) return;
      o.userData.__swb = o.material.color.getHex();
      recs.push({ m:o.material, base:o.userData.__swb, water:true, from:o.material.color.clone(), to:o.material.color.clone() });
    });
  }
  function waterTarget(base){
    var c = new G.Color(base), h = {}; c.getHSL(h);
    if (season === 'spring') c.setHSL((h.h + 0.01) % 1, c01(h.s * 1.05), c01(h.l * 1.08));
    else if (season === 'summer') c.setHSL(h.h, c01(h.s * 1.22), c01(h.l * 0.92));
    else if (season === 'autumn'){ c.setHSL(h.h, c01(h.s * 0.92), c01(h.l * 0.86)); c.lerp(new G.Color(0x2d5a6e), 0.2); }
    else { c.setHSL(h.h, c01(h.s * 0.35), c01(h.l * 1.12)); c.lerp(new G.Color(0x8fb0c4), 0.40); }
    return c;
  }
  function beginTween(){
    var si = ORDER.indexOf(season);
    for (var i = 0; i < recs.length; i++){ var r = recs[i]; r.from.copy(r.m.color);
      if (r.water) r.to.copy(waterTarget(r.base)); else { var arr = PAL[r.base]; r.to.setHex(arr ? arr[si] : r.base); }
    }
    tw = { t0:(typeof performance !== 'undefined' ? performance.now() : Date.now()), dur:1100 };
  }
  // —— 天空/雾/灯基线快照 ——
  function readSky(){
    var bg = scene.background;
    if (bg && bg.image && typeof bg.image.getContext === 'function'){
      try { var cx = bg.image.getContext('2d'), pt = cx.getImageData(1, 0, 1, 1).data, pb = cx.getImageData(1, 255, 1, 1).data;
        var mk = function(d){ var c = new G.Color(); c.setRGB(d[0] / 255, d[1] / 255, d[2] / 255, G.SRGBColorSpace); return c; };
        return { top:mk(pt), bot:mk(pb) };
      } catch(e){ return null; }
    }
    return null;
  }
  function snap(k){
    if (zb[k]) return zb[k];
    var sk = readSky();
    var z = { dark:(k === 'town' || k === 'exotic' || k === 'rain'), skyTop:sk ? sk.top : null, skyBot:sk ? sk.bot : null,
      fog:scene.fog && scene.fog.color ? scene.fog.color.clone() : new G.Color(0xffffff),
      fogD:scene.fog && scene.fog.density != null ? scene.fog.density : 0.008,
      amb:ambientLight.color.clone(), ambI:ambientLight.intensity,
      moon:moon.color.clone(), moonI:moon.intensity, rim:rim.color.clone(), rimI:rim.intensity,
      moonPos:moon.position.clone() };
    zb[k] = z; return z;
  }
  function applySky(k){
    var z = zb[k], p = SKY[season];
    if (k === 'rain') return;
    if (z.dark){
      var q = SKY.night[season];
      ambientLight.color.copy(z.amb).lerp(new G.Color(q.amb[0]), q.amb[1]); ambientLight.intensity = z.ambI;
      moon.color.copy(z.moon); moon.intensity = z.moonI * q.moonI; rim.color.copy(z.rim); rim.intensity = z.rimI;
      if (scene.fog){ scene.fog.color.copy(z.fog); scene.fog.density = z.fogD * q.fogD; }
      if (z.skyTop && z.skyBot){ var sc = q.sky[0]; scene.background = skyTexture(k + ':' + season, tr(z.skyBot, 0, sc, q.sky[1], null, 0), tr(z.skyTop, 0, sc, q.sky[1], null, 0)); }
      return;
    }
    if (z.skyTop && z.skyBot){
      var topC = tr(z.skyTop, p.top[0], p.top[1], p.top[2], p.top[3], p.top[4]);
      var botC = tr(z.skyBot, p.bot[0], p.bot[1], p.bot[2], p.bot[3], p.bot[4]);
      scene.background = skyTexture(k + ':' + season, botC, topC);
    }
    if (scene.fog){ scene.fog.color.copy(tr(z.fog, 0, p.fog[0], 1, p.fog[1], p.fog[2])); scene.fog.density = z.fogD * p.fogD; }
    ambientLight.color.copy(z.amb).lerp(new G.Color(p.amb[0]), p.amb[1]); ambientLight.intensity = z.ambI * p.ambI;
    moon.color.copy(z.moon).lerp(new G.Color(p.moon[0]), p.moon[1]); moon.intensity = z.moonI * p.moonI;
    rim.color.copy(z.rim).lerp(new G.Color(p.rim[0]), p.rim[1]); rim.intensity = z.rimI * p.rimI;
    moon.position.copy(z.moonPos).add(new G.Vector3(p.sun[0], p.sun[1], p.sun[2]));
  }
  // —— 树：按季换装 ——
  function collectTrees(key, root){
    if (!root){ treesByKey[key] = treesByKey[key] || []; return treesByKey[key]; }
    var arr = []; root.traverse(function(o){ if (o.userData && o.userData.tree) arr.push(o); });
    treesByKey[key] = arr; return arr;
  }
  function applyTrees(key){
    var arr = treesByKey[key]; if (!arr) return;
    for (var i = 0; i < arr.length; i++){
      var u = arr[i].userData.tree, sc = 1, caV = true, brV = false, flV = false, snV = false;
      if (season === 'spring'){ sc = 1.0; flV = u.flower; }
      else if (season === 'summer'){ sc = 1.09; }
      else if (season === 'autumn'){ sc = 0.97; }
      else { if (u.dec){ caV = false; brV = true; } else { sc = 0.92; snV = true; } }
      u.ca.visible = caV; u.cb.visible = caV; u.br.visible = brV; u.fl.visible = flV; u.snow.visible = snV;
      u.ca.scale.setScalar(sc); u.cb.scale.setScalar(sc);
    }
  }
  function applyAllTrees(){ for (var k in treesByKey) applyTrees(k); }
  // —— 城市/城镇冬雪斑 ——
  function ensureSnow(key, root){
    if (snowGroups[key] !== undefined) return snowGroups[key];
    if (key !== 'town' && key !== 'city'){ snowGroups[key] = null; return null; }
    var idx = -1, zl = World.list(); for (var j = 0; j < zl.length; j++) if (zl[j].key === key) idx = j;
    var inf = idx >= 0 ? World.info(idx) : null, b = inf && inf.bound ? inf.bound : { x0:-10, x1:10, z0:-30, z1:8 };
    var g = new G.Group(); g.visible = false; root.add(g);
    var m = new G.MeshStandardMaterial({ color:0xf1f5fa, roughness:0.92, metalness:0.0, polygonOffset:true, polygonOffsetFactor:-2 });
    var city = (key === 'city'), cnt = city ? 34 : 40, y0 = city ? 0.032 : 0.14;
    for (var i = 0; i < cnt; i++){
      var r = city ? (0.45 + Math.random() * 0.85) : (0.5 + Math.random() * 1.4), px = b.x0 + Math.random() * (b.x1 - b.x0), pz = b.z0 + Math.random() * (b.z1 - b.z0);
      var c = new G.Mesh(new G.CircleGeometry(r, 10), m); c.rotation.x = -Math.PI / 2; c.rotation.z = Math.random() * 3;
      c.position.set(px, y0 + (i % 3) * 0.004, pz); c.scale.y = 0.6 + Math.random() * 0.6; g.add(c);
    }
    snowGroups[key] = g; return g;
  }
  function applySnow(){ var w = (season === 'winter'); for (var k in snowGroups){ var g = snowGroups[k]; if (g) g.visible = w; } }
  // —— 切换 ——
  function onZone(k){
    curKey = k;
    if (k === 'rain'){ updateBar(); return; }
    var idx = -1, zl = World.list(); for (var i = 0; i < zl.length; i++) if (zl[i].key === k){ idx = i; break; }
    var inf = idx >= 0 ? World.info(idx) : null, root = inf && inf.root ? inf.root : null;
    scan(); snap(k); applySky(k);
    collectTrees(k, root); ensureSnow(k, root);
    applyAllTrees(); applySnow();
    beginTween();
    try { Amb.style(SA[season]); } catch(e){}
    updateBar();
  }
  function setSeason(s, silent){
    if (ORDER.indexOf(s) < 0) s = autoSeason();
    season = s; auto = false;
    applyAllTrees(); applySnow(); beginTween();
    if (curKey && curKey !== 'rain'){ try { Amb.style(SA[season]); } catch(e){} }
    updateBar();
    if (!silent && typeof setBubble === 'function') setBubble('<b>' + INFO[s].n + '</b> · ' + INFO[s].tip, 2600);
  }
  function next(){ setSeason(ORDER[(ORDER.indexOf(season) + 1) % 4]); }
  function setAuto(){ auto = true; var s = autoSeason(); season = s; applyAllTrees(); applySnow(); beginTween(); if (curKey && curKey !== 'rain'){ try { Amb.style(SA[season]); } catch(e){} } updateBar(); if (typeof setBubble === 'function') setBubble('<b>' + INFO[s].n + '</b> · ' + INFO[s].tip + '（随节气）', 2600); }
  function buildBar(){
    var css = document.createElement('style');
    css.textContent = '#seasonBar{position:fixed;left:50%;top:46px;transform:translateX(-50%);z-index:23;display:flex;gap:6px;pointer-events:auto}' +
      '#seasonBar button{padding:4px 12px;font-size:12px;border-radius:999px;letter-spacing:1px;cursor:pointer;background:rgba(14,22,34,.72);color:#e6eef8;border:1px solid rgba(200,220,245,.35);backdrop-filter:blur(6px);font-family:inherit;text-shadow:0 1px 2px rgba(0,0,0,.5)}' +
      '#seasonBar button.on{background:rgba(255,212,122,.30);border-color:rgba(255,212,122,.9);color:#ffe6ad;font-weight:700;box-shadow:0 0 10px rgba(255,212,122,.28)}' +
      '#seasonBar button.auto{opacity:.72;font-size:11px;padding:4px 9px}';
    document.head.appendChild(css);
    barEl = document.createElement('div'); barEl.id = 'seasonBar';
    ORDER.forEach(function(s){ var b = document.createElement('button'); b.textContent = INFO[s].n; b.dataset.s = s; b.title = INFO[s].tip;
      b.addEventListener('click', function(){ setSeason(s); }); barEl.appendChild(b); });
    var a = document.createElement('button'); a.textContent = '随节气'; a.dataset.s = '_auto'; a.className = 'auto'; a.title = '按当前月份自动定季（3-5春 6-8夏 9-11秋 12-2冬）';
    a.addEventListener('click', function(){ setAuto(); }); barEl.appendChild(a);
    document.body.appendChild(barEl);
  }
  function updateBar(){
    if (!barEl) return;
    Array.prototype.forEach.call(barEl.children, function(b){ var s = b.dataset.s;
      b.className = (s === '_auto' ? 'auto ' : '') + ((s === '_auto') ? (auto ? 'on' : '') : (!auto && s === season ? 'on' : '')); });
  }
  function update(dt, t){
    if (tw){ var nowMs = (typeof performance !== 'undefined' ? performance.now() : Date.now()); var tt = (nowMs - tw.t0) / tw.dur; var k = tt >= 1 ? 1 : sm(Math.max(0, tt));
      for (var i = 0; i < recs.length; i++){ var r = recs[i]; r.m.color.copy(r.from).lerp(r.to, k); }
      if (tt >= 1) tw = null;
    }
    var arr = treesByKey[curKey];
    if (arr && arr.length){ for (var j = 0; j < arr.length; j++){ var g = arr[j], u = g.userData.tree;
      g.rotation.z = Math.sin(t * 1.1 + u.ph) * 0.012; g.rotation.x = Math.cos(t * 0.9 + u.ph) * 0.008; } }
  }
  season = autoSeason();
  buildBar();
  return { onZone:onZone, setSeason:setSeason, next:next, setAuto:setAuto, update:update,
    cur:function(){ return season; }, auto:function(){ return auto; }, info:function(){ return INFO[season]; },
    order:ORDER, palette:function(){ return PAL; }, state:function(){ return { season:season, auto:auto, zone:curKey, recs:recs.length, trees:(treesByKey[curKey] || []).length, snow:!!snowGroups[curKey] }; } };
})();
var _sz3 = Snd.setZone;
Snd.setZone = function(k){ _sz3(k); Seasons.onZone(k); };
var _wfS = World.frame;
World.frame = function(dt, t){ _wfS(dt, t); Seasons.update(dt, t); };

"""
MARK = "// ---------- 状态 ----------"
assert s.count(MARK) == 1
s = s.replace(MARK, SEASONS + MARK, 1)

# ---------- 4. 按键 T 切季 ----------
OLD_KEY = "    if (e.key.toLowerCase() === 'm') Snd.toggle();"
NEW_KEY = "    if (e.key.toLowerCase() === 't' && !e.repeat){ if (typeof Seasons !== 'undefined') Seasons.next(); }\n" + OLD_KEY
assert s.count(OLD_KEY) == 1
s = s.replace(OLD_KEY, NEW_KEY, 1)

# ---------- 5. 导出 __dao.Seasons ----------
OLD_EXP = "window.__dao.World = World; window.__dao.setZone = World.setZone;"
NEW_EXP = "window.__dao.Seasons = Seasons; window.__dao.World = World; window.__dao.setZone = World.setZone;"
assert s.count(OLD_EXP) == 1
s = s.replace(OLD_EXP, NEW_EXP, 1)

# ---------- 6. 标题 ----------
OLD_T = "<title>道 · 万象世界 v3.9（角色重构 · DaoFig 手办质感九角"
NEW_T = "<title>道 · 万象世界 v4.0（四时之境 · 春夏秋冬季节场景 · 角色重构 · DaoFig 手办质感九角"
assert s.count(OLD_T) == 1
s = s.replace(OLD_T, NEW_T, 1)

io.open(dst, 'w', encoding='utf-8', newline='').write(s)
b = s.encode('utf-8')
print('WROTE', dst, len(b), hashlib.md5(b).hexdigest())