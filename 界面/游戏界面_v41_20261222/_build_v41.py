# -*- coding: utf-8 -*-
# v4.1 构建（2026-12-22）：在 v4.0 上叠「天候 Weather」——晴/暖阳/烈日/阴/风/雨/雪
# 并修复 v4.0 手动换季时天光/雾/灯未同步重算的问题（setSeason/setAuto 补 applySky）
import io, os, hashlib
D = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(D, '万象世界_v40.html')
dst = os.path.join(D, '万象世界_v41.html')
s = io.open(src, encoding='utf-8').read()

# ---------- 1. Seasons 小改：版本号 ver / 换季补 applySky / 树摆受风力 / 导出 ----------
R = []
R.append(("var season = 'spring', auto = true, curKey = '', recs = [], tw = null, barEl = null;",
          "var season = 'spring', auto = true, curKey = '', recs = [], tw = null, barEl = null, ver = 0;"))
R.append(("""  function onZone(k){
    curKey = k;
    if (k === 'rain'){ updateBar(); return; }""",
          """  function onZone(k){
    curKey = k; ver++;
    if (k === 'rain'){ updateBar(); return; }"""))
R.append(("""  function setSeason(s, silent){
    if (ORDER.indexOf(s) < 0) s = autoSeason();
    season = s; auto = false;
    applyAllTrees(); applySnow(); beginTween();
    if (curKey && curKey !== 'rain'){ try { Amb.style(SA[season]); } catch(e){} }
    updateBar();""",
          """  function setSeason(s, silent){
    if (ORDER.indexOf(s) < 0) s = autoSeason();
    season = s; auto = false; ver++;
    applyAllTrees(); applySnow(); beginTween();
    if (curKey && curKey !== 'rain'){ applySky(curKey); try { Amb.style(SA[season]); } catch(e){} }
    updateBar();"""))
R.append(("function setAuto(){ auto = true; var s = autoSeason(); season = s; applyAllTrees(); applySnow(); beginTween(); if (curKey && curKey !== 'rain'){ try { Amb.style(SA[season]); } catch(e){} } updateBar();",
          "function setAuto(){ auto = true; var s = autoSeason(); season = s; ver++; applyAllTrees(); applySnow(); beginTween(); if (curKey && curKey !== 'rain'){ applySky(curKey); try { Amb.style(SA[season]); } catch(e){} } updateBar();"))
R.append(("""    var arr = treesByKey[curKey];
    if (arr && arr.length){ for (var j = 0; j < arr.length; j++){ var g = arr[j], u = g.userData.tree;
      g.rotation.z = Math.sin(t * 1.1 + u.ph) * 0.012; g.rotation.x = Math.cos(t * 0.9 + u.ph) * 0.008; } }""",
          """    var wk = 1; try { if (typeof Weather !== 'undefined' && Weather) wk = Weather.windK(t); } catch(e){}
    var amp = 0.012 * wk, frq = 1.1 + Math.max(0, wk - 1) * 0.22;
    var arr = treesByKey[curKey];
    if (arr && arr.length){ for (var j = 0; j < arr.length; j++){ var g = arr[j], u = g.userData.tree;
      g.rotation.z = Math.sin(t * frq + u.ph) * amp; g.rotation.x = Math.cos(t * frq * 0.86 + u.ph * 1.3) * amp * 0.68; } }"""))
R.append(("order:ORDER, palette:function(){ return PAL; }, state:function(){ return { season:season, auto:auto, zone:curKey, recs:recs.length, trees:(treesByKey[curKey] || []).length, snow:!!snowGroups[curKey] }; } };",
          "order:ORDER, palette:function(){ return PAL; }, ver:function(){ return ver; }, key:function(){ return curKey; }, style:function(){ return SA[season]; }, state:function(){ return { season:season, auto:auto, zone:curKey, recs:recs.length, trees:(treesByKey[curKey] || []).length, snow:!!snowGroups[curKey] }; } };"))
for a, b in R:
    assert s.count(a) == 1, 'MISS: ' + a[:60]
    s = s.replace(a, b, 1)

# ---------- 2. Amb.update 加 wind 模式：粒子被风横吹 ----------
OW = """        } else {
          arr[j] += Math.sin(t * 0.4 * mm.sp + mm.ph) * 0.5 * dt;"""
NW = """        } else if (d.mode === 'wind'){
          arr[j] += (d.sp * mm.sp * 4.2 + Math.sin(t * 1.7 + mm.ph) * 0.8) * dt;
          arr[j+1] += (Math.sin(t * 2.1 + mm.ph) * 0.9 - 0.10) * dt;
          arr[j+2] += Math.cos(t * 1.3 + mm.ph) * 0.7 * dt;
          if (arr[j] > A[1]){ arr[j] = A[0]; arr[j+1] = A[2] + Math.random() * (A[3] - A[2]); arr[j+2] = A[4] + Math.random() * (A[5] - A[4]); }
          if (arr[j+1] < A[2]) arr[j+1] = A[3]; else if (arr[j+1] > A[3]) arr[j+1] = A[2];
          if (arr[j+2] < A[4]) arr[j+2] = A[5]; else if (arr[j+2] > A[5]) arr[j+2] = A[4];
        } else {
          arr[j] += Math.sin(t * 0.4 * mm.sp + mm.ph) * 0.5 * dt;"""
assert s.count(OW) == 1, 'MISS amb wind'
s = s.replace(OW, NW, 1)

# ---------- 3. 注入 Weather 模块（放在 Seasons 之后、状态之前） ----------
WEATHER = r"""
// ==================== 天候 Weather v1.0（v4.1）：晴 / 暖阳 / 烈日 / 阴 / 风 / 雨 / 雪 ====================
// 叠在「四时」上：天光、雾、光照、太阳光斑、云层、雨丝、季节飞物（风时横飞）、树摇风力 随天候而变
var Weather = (function(){
  var G = THREE;
  var ORDER = ['clear','warm','sun','overcast','wind','rain','snow'];
  var INFO = {
    clear:{ n:'晴', tip:'天朗气清，微风拂树' },
    warm:{ n:'暖阳', tip:'暖阳斜照，柔光铺地' },
    sun:{ n:'烈日', tip:'夏日当空，骄阳炽烈' },
    overcast:{ n:'阴', tip:'阴云四合，天光转淡' },
    wind:{ n:'风', tip:'大风起兮，树摇云走' },
    rain:{ n:'雨', tip:'细雨斜风，湿了长街' },
    snow:{ n:'雪', tip:'白雪纷纷，天地素净' }
  };
  var AUTO = { spring:'warm', summer:'sun', autumn:'clear', winter:'snow' };
  var NIGHT = { town:1, exotic:1 };
  // w 风强（1=当季微风）；cloud 云量(0-1)；over 压顶阴云；drift 云速；sunV 太阳光斑强度；top/bot/fog/amb/moon/rim 相对当季基调的偏移
  var WX = {
    clear:   { w:1.0,  cloud:0.55, cloudC:0xffffff, cloudOp:0.86, drift:1.0, sunV:0 },
    warm:    { w:1.15, cloud:0.40, cloudC:0xfff1dc, cloudOp:0.82, drift:0.9, sunV:0.85, sunOff:[30,13,-86], sun:[-3.6,2.4,-2.0],
               top:[0.01,1.02,1.04,0xffd9a8,0.24], bot:[0,1.08,1.04,0xffd8a8,0.26],
               fog:[0.95,0xffe2bf,0.30], fogD:1.05, amb:[0xffe8c8,0.34], ambI:1.07, moon:[0xffdba6,0.62], moonI:1.12, rim:[0xffc080,0.5], rimI:1.18 },
    sun:     { w:0.8,  cloud:0.30, cloudC:0xffffff, cloudOp:0.74, drift:0.7, sunV:1.0, sunOff:[26,20,-88], sun:[-3.2,5.2,-2.4],
               top:[0,1.04,1.06,0x3d8fe0,0.18], bot:[0,1.16,1.05,0xe8f4ff,0.18],
               fog:[1.0,0xd8ecfb,0.55], fogD:0.68, amb:[0xfff6e4,0.28], ambI:1.20, moon:[0xfff0cc,0.6], moonI:1.42, rim:[0xffe0b0,0.35], rimI:1.12 },
    overcast:{ w:1.25, cloud:1.0, cloudC:0xa9b4c2, cloudOp:0.96, drift:0.8, over:1, sunV:0,
               top:[0,0.45,1.0,0xaeb9c7,0.66], bot:[0,0.5,1.0,0xbcc6d2,0.62],
               fog:[0.5,0xb6c1cd,0.58], fogD:1.62, amb:[0xc2ccd8,0.55], ambI:0.86, moon:[0xc2ccd8,0.75], moonI:0.30, rim:[0xb8c4d0,0.6], rimI:0.42 },
    wind:    { w:5.0,  cloud:0.85, cloudC:0xf4f8fc, cloudOp:0.90, drift:6.5, sunV:0.45, sunOff:[20,22,-90], sun:[-1.2,1.4,0.4],
               top:[-0.01,1.08,0.97,null,0], bot:[0,1.05,1.0,0xf0f6ff,0.12],
               fog:[1.0,0xe6eef6,0.12], fogD:0.96, amb:[0xf0f5fb,0.18], ambI:1.02, moon:[0xfff8ea,0.35], moonI:1.02, rim:[0xd0e2f5,0.3], rimI:1.0 },
    rain:    { w:2.4,  cloud:1.0, cloudC:0x8794a6, cloudOp:0.97, drift:2.4, over:1, sunV:0,
               top:[0,0.42,0.86,0x64768a,0.74], bot:[0,0.48,0.92,0x7e8fa2,0.68],
               fog:[0.55,0x7d8fa2,0.66], fogD:1.95, amb:[0x9fb0c4,0.62], ambI:0.70, moon:[0x9fb0c4,0.8], moonI:0.22, rim:[0x9fb0c4,0.7], rimI:0.40 },
    snow:    { w:1.6,  cloud:0.95, cloudC:0xdde5ee, cloudOp:0.95, drift:1.2, over:1, sunV:0,
               top:[0,0.5,1.02,0xc9d5e2,0.62], bot:[0,0.55,1.02,0xe2e9f1,0.60],
               fog:[0.6,0xd8e2ec,0.62], fogD:1.75, amb:[0xdde8f5,0.45], ambI:0.98, moon:[0xdbe6f5,0.7], moonI:0.56, rim:[0xcfe0f2,0.55], rimI:0.85 }
  };
  var weather = AUTO[Seasons.cur()] || 'clear', auto = true, curKey = '', nb = null, lastVer = -1, lastZone = '', lastSeason = '', barEl = null;
  function c01(v){ return Math.max(0, Math.min(1, v)); }
  function tr(c, dh, ds, dl, mixHex, mixK){
    var c2 = c.clone(), h = {}; c2.getHSL(h);
    c2.setHSL((h.h + dh + 1) % 1, c01(h.s * ds), c01(h.l * dl));
    if (mixHex != null && mixK) c2.lerp(new G.Color(mixHex), mixK);
    return c2;
  }
  // —— 云层（16 团，随风漂移；阴/雨/雪压顶变灰，晴/暖阳/烈日轻薄洁白） ——
  var cloudMat = new G.MeshStandardMaterial({ color:0xffffff, roughness:1.0, metalness:0.0, transparent:true, opacity:0.88, depthWrite:false, fog:false });
  var cloudLayer = new G.Group(); cloudLayer.visible = false; scene.add(cloudLayer);
  var clouds = [];
  (function(){
    var sg = new G.SphereGeometry(1, 9, 7);
    for (var i = 0; i < 16; i++){
      var g = new G.Group(), base = 2.5 + (i % 4) * 0.55;
      for (var j = 0; j < 5; j++){
        var m = new G.Mesh(sg, cloudMat), r = base * (0.55 + ((i * 7 + j * 13) % 10) / 15);
        m.position.set((j - 2) * base * 0.95 + (((i + j) % 3) - 1) * 0.5, (((i * 3 + j) % 5) - 2) * 0.32, (((i * 5 + j) % 5) - 2) * 0.5);
        m.scale.set(r * 1.45, r * 0.72, r); g.add(m);
      }
      g.position.set(-92 + i * 12 + (i % 3) * 4, 17.5 + (i % 5) * 3.2, -96 + (i % 4) * 21);
      g.userData = { bs:0.82 + (i % 4) * 0.08, sp:0.72 + (i % 5) * 0.12, ph:i * 1.7, y0:g.position.y };
      cloudLayer.add(g); clouds.push(g);
    }
  })();
  // —— 太阳光斑（烈日炽白 / 暖阳金橙 / 大风天薄日） ——
  function makeSunTex(){
    var cv = document.createElement('canvas'); cv.width = cv.height = 128; var c2 = cv.getContext('2d');
    var gr = c2.createRadialGradient(64, 64, 0, 64, 64, 64);
    gr.addColorStop(0, 'rgba(255,252,240,1)'); gr.addColorStop(0.14, 'rgba(255,244,210,0.95)');
    gr.addColorStop(0.36, 'rgba(255,214,150,0.38)'); gr.addColorStop(0.70, 'rgba(255,196,120,0.10)'); gr.addColorStop(1, 'rgba(255,190,110,0)');
    c2.fillStyle = gr; c2.fillRect(0, 0, 128, 128);
    var t = new G.CanvasTexture(cv); if (G.SRGBColorSpace) t.colorSpace = G.SRGBColorSpace; return t;
  }
  var stx = makeSunTex();
  var sunCoreMat = new G.SpriteMaterial({ map:stx, color:0xffffff, transparent:true, opacity:1, depthWrite:false, blending:G.AdditiveBlending, fog:false });
  var sunHaloMat = new G.SpriteMaterial({ map:stx, color:0xfff0d0, transparent:true, opacity:0.36, depthWrite:false, blending:G.AdditiveBlending, fog:false });
  var sunCore = new G.Sprite(sunCoreMat), sunHalo = new G.Sprite(sunHaloMat);
  sunCore.renderOrder = 7; sunHalo.renderOrder = 6; sunCore.visible = sunHalo.visible = false; scene.add(sunHalo); scene.add(sunCore);
  // —— 雨丝（520 条 LineSegments，绕相机循环，带一点风斜） ——
  var RN = 520, rpos = new Float32Array(RN * 6), rdrops = [];
  for (var ri = 0; ri < RN; ri++) rdrops.push({ x:0, y:-1, z:0, l:0.65 + Math.random() * 0.6, s:0.78 + Math.random() * 0.5, live:false });
  var rgeo = new G.BufferGeometry(); rgeo.setAttribute('position', new G.BufferAttribute(rpos, 3));
  var rmat = new G.LineBasicMaterial({ color:0xbdd6ee, transparent:true, opacity:0.55, depthWrite:false });
  var rainLines = new G.LineSegments(rgeo, rmat); rainLines.frustumCulled = false; rainLines.visible = false; scene.add(rainLines);
  // —— 雪片（420 枚 Points，绕相机循环；下雪天候专用，非冬季也能下） ——
  var SN = 420, spos = new Float32Array(SN * 3), sdrop = [];
  for (var si = 0; si < SN; si++) sdrop.push({ rx:Math.random() * 48 - 24, ry:Math.random() * 15, rz:Math.random() * 38 - 30, s:0.8 + Math.random() * 0.7, ph:Math.random() * 6.28 });
  var sgeo = new G.BufferGeometry(); sgeo.setAttribute('position', new G.BufferAttribute(spos, 3));
  var smat = new G.PointsMaterial({ color:0xffffff, size:0.20, transparent:true, opacity:0.95, depthWrite:false, sizeAttenuation:true });
  var snowPts = new G.Points(sgeo, smat); snowPts.frustumCulled = false; snowPts.visible = false; scene.add(snowPts);
  function updateSnow(dt, t){
    var cx = camera.position.x, cz = camera.position.z, wk = windK(t), drift = 0.45 + wk * 0.55;
    for (var i = 0; i < SN; i++){
      var d = sdrop[i], j = i * 3;
      d.ry -= d.s * 1.9 * dt; d.rx += (drift + Math.sin(t * 1.4 + d.ph) * 0.45) * dt; d.rz += Math.cos(t * 1.1 + d.ph) * 0.30 * dt;
      if (d.ry < 0.08){ d.ry = 13.5 + Math.random() * 3.5; d.rx = Math.random() * 48 - 24; d.rz = Math.random() * 38 - 30; }
      if (d.rx > 24) d.rx -= 48; if (d.rz > 8) d.rz -= 38; else if (d.rz < -30) d.rz += 38;
      spos[j] = cx + d.rx; spos[j+1] = d.ry; spos[j+2] = cz + d.rz;
    }
    sgeo.attributes.position.needsUpdate = true;
  }
  // —— 读天空像素（取 Seasons 当季基调的中性基线） ——
  function readSky(){
    var bg = scene.background;
    if (bg && bg.image && typeof bg.image.getContext === 'function'){
      try { var cx = bg.image.getContext('2d'); if (!cx) return null;
        var pt = cx.getImageData(1, 0, 1, 1).data, pb = cx.getImageData(1, 255, 1, 1).data;
        var mk = function(d){ var c = new G.Color(); c.setRGB(d[0] / 255, d[1] / 255, d[2] / 255, G.SRGBColorSpace); return c; };
        return { top:mk(pt), bot:mk(pb) };
      } catch(e){ return null; }
    }
    return null;
  }
  function grab(){
    if (!curKey || curKey === 'rain') return;
    var sk = readSky();
    nb = { dark:!!NIGHT[curKey], skyTop: sk ? sk.top : null, skyBot: sk ? sk.bot : null,
      fog: scene.fog && scene.fog.color ? scene.fog.color.clone() : null,
      fogD: scene.fog && scene.fog.density != null ? scene.fog.density : 0.008,
      amb: ambientLight.color.clone(), ambI: ambientLight.intensity,
      moon: moon.color.clone(), moonI: moon.intensity, moonPos: moon.position.clone(),
      rim: rim.color.clone(), rimI: rim.intensity };
  }
  function refreshAmb(){
    try {
      var sa = Seasons.style(); if (!sa) return;
      var st = { c:sa.c, s:sa.s, op:sa.op, mode:sa.mode, sp:sa.sp, k:sa.k };
      if (weather === 'rain' || weather === 'overcast'){ st = { k:0.10, op:0.32 }; }
      else if (weather === 'snow'){ st = { c:0xffffff, s:0.25, op:0.95, mode:'fall', sp:0.55, k:1.85 }; }
      else if (weather === 'wind'){
        var se = Seasons.cur();
        st = { c:(se === 'spring' ? 0xffc2d6 : se === 'summer' ? 0x9ad86a : se === 'autumn' ? 0xffb24a : 0xffffff), s:(se === 'winter' ? 0.19 : 0.21), op:0.92, mode:'wind', sp:2.0, k:(se === 'winter' ? 1.15 : 1.0) };
      }
      else if (weather === 'sun'){ st = { c:0xfff3cc, s:0.10, op:0.78, mode:'float', sp:0.38, k:0.42 }; }
      else if (weather === 'warm'){ st = { c:0xffe4ac, s:0.11, op:0.80, mode:'float', sp:0.26, k:0.48 }; }
      Amb.style(st);
    } catch(e){}
  }
  function fxVisible(){
    var p = WX[weather], dk = nb ? !!nb.dark : false, k = curKey, isRain = (!k || k === 'rain');
    rainLines.visible = (!isRain && weather === 'rain');
    snowPts.visible = (!isRain && weather === 'snow');
    var ownSky = (k === 'mountain' || k === 'sky');
    cloudLayer.visible = !!(!isRain && (!dk || !!p.over) && (!ownSky || !!p.over || weather === 'wind'));
    var showS = !!(!isRain && !dk && p.sunV > 0);
    sunCore.visible = sunHalo.visible = showS;
  }
  function apply(){
    if (!curKey || curKey === 'rain' || !nb){ fxVisible(); return; }
    var p = WX[weather], dk = !!nb.dark;
    if (nb.skyTop && nb.skyBot){
      var topC = nb.skyTop.clone(), botC = nb.skyBot.clone();
      if (p.top) topC = tr(nb.skyTop, p.top[0], p.top[1], p.top[2], p.top[3], p.top[4]);
      if (p.bot) botC = tr(nb.skyBot, p.bot[0], p.bot[1], p.bot[2], p.bot[3], p.bot[4]);
      scene.background = skyTexture(curKey + ':wx:' + weather + ':' + lastSeason, botC, topC);
    }
    if (scene.fog && nb.fog){
      if (p.fog) scene.fog.color.copy(tr(nb.fog, p.fog[0], 1, 1, p.fog[1], p.fog[2] * (dk ? 0.7 : 1))); else scene.fog.color.copy(nb.fog);
      scene.fog.density = nb.fogD * (p.fogD == null ? 1 : (dk ? 1 + (p.fogD - 1) * 0.55 : p.fogD));
    }
    if (p.amb) ambientLight.color.copy(nb.amb).lerp(new G.Color(p.amb[0]), p.amb[1] * (dk ? 0.6 : 1)); else ambientLight.color.copy(nb.amb);
    ambientLight.intensity = nb.ambI * (p.ambI == null ? 1 : (dk ? 1 + (p.ambI - 1) * 0.5 : p.ambI));
    if (p.moon) moon.color.copy(nb.moon).lerp(new G.Color(p.moon[0]), p.moon[1] * (dk ? 0.6 : 1)); else moon.color.copy(nb.moon);
    moon.intensity = nb.moonI * (p.moonI == null ? 1 : (dk ? 1 + (p.moonI - 1) * 0.45 : p.moonI));
    if (p.rim) rim.color.copy(nb.rim).lerp(new G.Color(p.rim[0]), p.rim[1] * (dk ? 0.5 : 1)); else rim.color.copy(nb.rim);
    rim.intensity = nb.rimI * (p.rimI == null ? 1 : p.rimI);
    if (p.sun) moon.position.copy(nb.moonPos).add(new G.Vector3(p.sun[0], p.sun[1], p.sun[2])); else moon.position.copy(nb.moonPos);
    cloudMat.color.setHex(p.cloudC); if (dk) cloudMat.color.multiplyScalar(0.42);
    cloudMat.opacity = dk ? 0.78 : p.cloudOp;
    cloudLayer.position.z = p.over ? 20 : 0;
    var nshow = Math.max(1, Math.round(clouds.length * p.cloud));
    for (var i = 0; i < clouds.length; i++){ var g = clouds[i]; g.visible = (i < nshow); g.scale.setScalar(g.userData.bs * (0.55 + p.cloud * 0.85)); }
    fxVisible();
    refreshAmb();
  }
  function windK(t){
    var w = WX[weather].w;
    if (weather === 'wind' && t != null) w *= (0.82 + 0.26 * Math.sin(t * 1.7) + 0.16 * Math.sin(t * 3.1 + 1.2));
    return w;
  }
  function updateClouds(dt, t){
    if (!cloudLayer.visible) return;
    var sp = 0.50 * WX[weather].drift * windK(t);
    for (var i = 0; i < clouds.length; i++){ var g = clouds[i]; if (!g.visible) continue;
      g.position.x += dt * sp * g.userData.sp;
      if (g.position.x > 98) g.position.x = -98;
      g.position.y = g.userData.y0 + Math.sin(t * 0.42 + g.userData.ph) * 0.22;
    }
  }
  function updateSun(){
    if (!sunCore.visible) return;
    var p = WX[weather], off = p.sunOff || [-32, 40, -88], v = p.sunV;
    sunCore.position.set(camera.position.x + off[0], camera.position.y + off[1], camera.position.z + off[2]);
    sunHalo.position.copy(sunCore.position);
    sunCoreMat.opacity = Math.min(1, 0.55 + v * 0.5); sunHaloMat.opacity = 0.16 + v * 0.20;
    sunCore.scale.setScalar(14 + v * 20); sunHalo.scale.setScalar(44 + v * 52);
    if (weather === 'warm'){ sunCoreMat.color.setHex(0xffe9c4); sunHaloMat.color.setHex(0xffc88a); }
    else if (weather === 'wind'){ sunCoreMat.color.setHex(0xf4f7fb); sunHaloMat.color.setHex(0xdce8f5); }
    else { sunCoreMat.color.setHex(0xffffff); sunHaloMat.color.setHex(0xfff0d0); }
  }
  function updateRain(dt){
    var cx = camera.position.x, cz = camera.position.z;
    for (var i = 0; i < RN; i++){
      var d = rdrops[i], j = i * 6;
      if (!d.live){ d.x = cx + Math.random() * 44 - 22; d.z = cz - 32 + Math.random() * 36; d.y = Math.random() * 15; d.live = true; }
      d.y -= d.s * 26 * dt; d.x += 2.6 * dt;
      if (d.y < 0.05 || Math.abs(d.x - cx) > 24 || d.z > cz + 6 || d.z < cz - 34){ d.x = cx + Math.random() * 44 - 22; d.z = cz - 32 + Math.random() * 36; d.y = 11 + Math.random() * 5; }
      var sl = 0.17 * d.l;
      rpos[j] = d.x; rpos[j+1] = d.y; rpos[j+2] = d.z;
      rpos[j+3] = d.x + sl; rpos[j+4] = d.y - d.l; rpos[j+5] = d.z;
    }
    rgeo.attributes.position.needsUpdate = true;
  }
  function update(dt, t){
    var k = Seasons.key(), v = Seasons.ver(), se = Seasons.cur();
    if (k !== lastZone || v !== lastVer || se !== lastSeason){
      if (se !== lastSeason && auto){ weather = AUTO[se] || 'clear'; updateBar(); }
      lastZone = k; lastVer = v; lastSeason = se; curKey = k;
      if (k && k !== 'rain'){ grab(); apply(); }
      else { cloudLayer.visible = false; rainLines.visible = false; snowPts.visible = false; sunCore.visible = sunHalo.visible = false; }
    }
    if (!curKey || curKey === 'rain') return;
    updateClouds(dt, t); updateSun(); if (rainLines.visible) updateRain(dt); if (snowPts.visible) updateSnow(dt, t);
  }
  function setWeather(w, silent){
    if (ORDER.indexOf(w) < 0) w = AUTO[Seasons.cur()] || 'clear';
    weather = w; auto = false;
    if (curKey && curKey !== 'rain'){ apply(); } else { fxVisible(); }
    updateBar();
    if (!silent && typeof setBubble === 'function'){
      if (curKey === 'rain') setBubble('<b>雨隘</b> · 此处常年夜雨，天候自成一境', 2600);
      else setBubble('<b>' + INFO[w].n + '</b> · ' + INFO[w].tip, 2600);
    }
  }
  function next(){ setWeather(ORDER[(ORDER.indexOf(weather) + 1) % ORDER.length]); }
  function setAuto(){
    auto = true; weather = AUTO[Seasons.cur()] || 'clear';
    if (curKey && curKey !== 'rain'){ apply(); } else { fxVisible(); }
    updateBar();
    if (typeof setBubble === 'function'){
      if (curKey === 'rain') setBubble('<b>雨隘</b> · 此处常年夜雨，天候自成一境', 2600);
      else setBubble('<b>' + INFO[weather].n + '</b> · ' + INFO[weather].tip + '（随天时：春润夏烈秋爽冬雪）', 2600);
    }
  }
  function buildBar(){
    var css = document.createElement('style');
    css.textContent = '#wxBar{position:fixed;left:50%;top:78px;transform:translateX(-50%);z-index:23;display:flex;gap:5px;pointer-events:auto}' +
      '#wxBar button{padding:3px 8px;font-size:11px;border-radius:999px;letter-spacing:.5px;cursor:pointer;background:rgba(14,22,34,.62);color:#dbe6f2;border:1px solid rgba(190,210,235,.30);backdrop-filter:blur(6px);font-family:inherit;text-shadow:0 1px 2px rgba(0,0,0,.5);white-space:nowrap}' +
      '#wxBar button.on{background:rgba(140,205,255,.30);border-color:rgba(150,212,255,.9);color:#dcf1ff;font-weight:700;box-shadow:0 0 10px rgba(140,205,255,.28)}' +
      '#wxBar button.auto{opacity:.72;font-size:10px;padding:3px 7px}';
    document.head.appendChild(css);
    barEl = document.createElement('div'); barEl.id = 'wxBar';
    ORDER.forEach(function(w){ var b = document.createElement('button'); b.textContent = INFO[w].n; b.dataset.w = w; b.title = INFO[w].tip;
      b.addEventListener('click', function(){ setWeather(w); }); barEl.appendChild(b); });
    var a = document.createElement('button'); a.textContent = '随天时'; a.dataset.w = '_auto'; a.className = 'auto'; a.title = '按当季自动定天候：春·暖阳 夏·烈日 秋·晴 冬·雪';
    a.addEventListener('click', function(){ setAuto(); }); barEl.appendChild(a);
    document.body.appendChild(barEl);
  }
  function updateBar(){
    if (!barEl) return;
    Array.prototype.forEach.call(barEl.children, function(b){ var w = b.dataset.w;
      b.className = (w === '_auto' ? 'auto ' : '') + ((w === '_auto') ? (auto ? 'on' : '') : (!auto && w === weather ? 'on' : '')); });
  }
  buildBar(); updateBar();
  return { update:update, setWeather:setWeather, next:next, setAuto:setAuto, windK:windK,
    order:ORDER, cur:function(){ return weather; }, auto:function(){ return auto; }, info:function(){ return INFO[weather]; }, autoOf:function(se){ return AUTO[se]; },
    state:function(){ var n = 0; for (var i = 0; i < clouds.length; i++) if (clouds[i].visible) n++;
      return { weather:weather, auto:auto, zone:curKey, wind:+windK().toFixed(2), clouds:(cloudLayer.visible ? n : 0), sun:sunCore.visible, rain:rainLines.visible, snow:snowPts.visible, dark: nb ? !!nb.dark : false }; },
    probe:function(){ var p = { fogD:(scene.fog && scene.fog.density != null) ? +scene.fog.density.toFixed(5) : null, ambI:+ambientLight.intensity.toFixed(3), moonI:+moon.intensity.toFixed(3), moonX:+moon.position.x.toFixed(2), moonY:+moon.position.y.toFixed(2), amb:ambientLight.color.getHexString(), c0x:+clouds[0].position.x.toFixed(3) };
      var sk = readSky(); if (sk){ p.skyTop = sk.top.getHexString(); p.skyBot = sk.bot.getHexString(); } return p; } };
})();
var _wfW = World.frame;
World.frame = function(dt, t){ _wfW(dt, t); Weather.update(dt, t); };

"""
MARK = "// ---------- 状态 ----------"
assert s.count(MARK) == 1
s = s.replace(MARK, WEATHER + MARK, 1)

# ---------- 4. 按键 Y 换天气 ----------
OLD_KEY = "    if (e.key.toLowerCase() === 'm') Snd.toggle();"
NEW_KEY = "    if (e.key.toLowerCase() === 'y' && !e.repeat){ if (typeof Weather !== 'undefined') Weather.next(); }\n" + OLD_KEY
assert s.count(OLD_KEY) == 1
s = s.replace(OLD_KEY, NEW_KEY, 1)

# ---------- 5. 导出 __dao.Weather ----------
OLD_EXP = "window.__dao.Seasons = Seasons; window.__dao.World = World; window.__dao.setZone = World.setZone;"
NEW_EXP = "window.__dao.Weather = Weather; window.__dao.Seasons = Seasons; window.__dao.World = World; window.__dao.setZone = World.setZone;"
assert s.count(OLD_EXP) == 1
s = s.replace(OLD_EXP, NEW_EXP, 1)

# ---------- 6. 标题 ----------
OLD_T = "<title>道 · 万象世界 v4.0（四时之境 · 春夏秋冬季节场景 · 角色重构 · DaoFig 手办质感九角"
NEW_T = "<title>道 · 万象世界 v4.1（四时天候 · 春夏秋冬 × 晴雨风雪阴 · 角色重构 · DaoFig 手办质感九角"
assert s.count(OLD_T) == 1
s = s.replace(OLD_T, NEW_T, 1)

io.open(dst, 'w', encoding='utf-8', newline='').write(s)
b = s.encode('utf-8')
print('WROTE', dst, len(b), hashlib.md5(b).hexdigest())