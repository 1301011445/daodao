# -*- coding: utf-8 -*-
# v4.2 构建（2026-12-22）：在 v4.1 上叠「昼夜 DayNight」——晨/昼/暮/夜 + 随现实时辰
# 另新增第 13 个场景「湖畔」：静水、栈桥、荷叶荷花、芦苇、垂柳、野鸭、远山
import io, os, hashlib
D = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(D, '万象世界_v41.html')
dst = os.path.join(D, '万象世界_v42.html')
s = io.open(src, encoding='utf-8').read()

# ==================== 1. Weather 补丁：给昼夜留接口 ====================
R = []
R.append((
"var weather = AUTO[Seasons.cur()] || 'clear', auto = true, curKey = '', nb = null, lastVer = -1, lastZone = '', lastSeason = '', barEl = null;",
"""var weather = AUTO[Seasons.cur()] || 'clear', auto = true, curKey = '', nb = null, lastVer = -1, lastZone = '', lastSeason = '', barEl = null, sunOvr = null;
  function nightNow(){ try { return (typeof DayNight !== 'undefined' && DayNight) ? DayNight.isDark() : false; } catch(e){ return false; } }
  function autoWeather(se){ var w = AUTO[se] || 'clear'; if (nightNow() && (w === 'warm' || w === 'sun')) w = 'clear'; return w; }"""))

R.append((
"""  function fxVisible(){
    var p = WX[weather], dk = nb ? !!nb.dark : false, k = curKey, isRain = (!k || k === 'rain');
    rainLines.visible = (!isRain && weather === 'rain');
    snowPts.visible = (!isRain && weather === 'snow');
    var ownSky = (k === 'mountain' || k === 'sky');
    cloudLayer.visible = !!(!isRain && (!dk || !!p.over) && (!ownSky || !!p.over || weather === 'wind'));
    var showS = !!(!isRain && !dk && p.sunV > 0);
    sunCore.visible = sunHalo.visible = showS;
  }""",
"""  function fxVisible(){
    var dk = nightNow(), k = curKey, isRain = (!k || k === 'rain');
    var wxn = (dk && (weather === 'warm' || weather === 'sun')) ? 'clear' : weather;
    var p = WX[wxn];
    var ph = 'day'; try { if (typeof DayNight !== 'undefined' && DayNight) ph = DayNight.cur(); } catch(e){}
    rainLines.visible = (!isRain && weather === 'rain');
    snowPts.visible = (!isRain && weather === 'snow');
    var ownSky = (k === 'mountain' || k === 'sky');
    cloudLayer.visible = !!(!isRain && (!dk || !!p.over) && (!ownSky || !!p.over || weather === 'wind'));
    var rise = (ph === 'dawn' || ph === 'dusk') && !p.over && weather !== 'rain' && weather !== 'snow';
    var dayDark = (ph === 'day' && nb && !!nb.dark && !p.over && !isRain);
    var showS = !!(!isRain && !dk && (p.sunV > 0 || rise || dayDark));
    sunCore.visible = sunHalo.visible = showS;
  }"""))

R.append((
"    var p = WX[weather], dk = !!nb.dark;",
"    var dk = nightNow(), wxn = (dk && (weather === 'warm' || weather === 'sun')) ? 'clear' : weather, p = WX[wxn];"))

R.append((
"""    fxVisible();
    refreshAmb();
  }
  function windK(t){
    var w = WX[weather].w;""",
"""    fxVisible();
    refreshAmb();
    try { if (typeof DayNight !== 'undefined' && DayNight) DayNight.onTop(); } catch(e){}
  }
  function windK(t){
    var w = WX[(nightNow() && (weather === 'warm' || weather === 'sun')) ? 'clear' : weather].w;"""))

R.append((
"""  function updateSun(){
    if (!sunCore.visible) return;
    var p = WX[weather], off = p.sunOff || [-32, 40, -88], v = p.sunV;""",
"""  function updateSun(){
    if (!sunCore.visible) return;
    if (sunOvr){ var o2 = sunOvr.off;
      sunCore.position.set(camera.position.x + o2[0], camera.position.y + o2[1], camera.position.z + o2[2]); sunHalo.position.copy(sunCore.position);
      sunCoreMat.color.setHex(sunOvr.core); sunHaloMat.color.setHex(sunOvr.halo); sunCoreMat.opacity = sunOvr.op; sunHaloMat.opacity = sunOvr.haloOp;
      sunCore.scale.setScalar(sunOvr.s); sunHalo.scale.setScalar(sunOvr.s * 3.2); return; }
    var p = WX[weather], off = p.sunOff || [-32, 40, -88], v = p.sunV;"""))

R.append((
"      if (se !== lastSeason && auto){ weather = AUTO[se] || 'clear'; updateBar(); }",
"      if (se !== lastSeason && auto){ weather = autoWeather(se); updateBar(); }"))

R.append((
"""  function setWeather(w, silent){
    if (ORDER.indexOf(w) < 0) w = AUTO[Seasons.cur()] || 'clear';
    weather = w; auto = false;""",
"""  function setWeather(w, silent){
    if (ORDER.indexOf(w) < 0) w = AUTO[Seasons.cur()] || 'clear';
    if (nightNow() && (w === 'warm' || w === 'sun')) w = 'clear';
    weather = w; auto = false;"""))

R.append((
"    auto = true; weather = AUTO[Seasons.cur()] || 'clear';\n    if (curKey && curKey !== 'rain'){ apply(); } else { fxVisible(); }",
"    auto = true; weather = autoWeather(Seasons.cur());\n    if (curKey && curKey !== 'rain'){ apply(); } else { fxVisible(); }"))

R.append((
"  return { update:update, setWeather:setWeather, next:next, setAuto:setAuto, windK:windK,",
"  return { update:update, setWeather:setWeather, next:next, setAuto:setAuto, windK:windK, refresh:function(){ if (curKey && curKey !== 'rain' && nb) apply(); }, baseline:function(){ return nb; }, autoWeather:autoWeather, cloudMat:cloudMat, sunOverride:function(o){ sunOvr = o; },"))

for a, b in R:
    assert s.count(a) == 1, 'MISS-W: ' + a[:70]
    s = s.replace(a, b, 1)

# ==================== 2. 昼夜 DayNight 模块（注入到 Weather 之后） ====================
DAYNIGHT = r"""
// ==================== 昼夜 DayNight v1.0（v4.2）：晨 / 昼 / 暮 / 夜 · 星月灯火 ====================
// 叠在天候之上：晨（朝霞暖橙低日）昼（原样）暮（落日熔金紫霞）夜（深蓝夜幕·星野·月轮·夜灯飞物）
// 夜底场景（城镇/异域）在 晨/昼/暮 会被提亮成白昼天光；雨隘保持常年夜雨
var DayNight = (function(){
  var G = THREE;
  var ORDER = ['dawn','day','dusk','night'];
  var INFO = {
    dawn:{ n:'晨', tip:'朝霞初染，日出于东' },
    day:{ n:'昼', tip:'天光大白，万物分明' },
    dusk:{ n:'暮', tip:'落日熔金，暮云合璧' },
    night:{ n:'夜', tip:'星垂平野，月上中天' }
  };
  function c01(v){ return Math.max(0, Math.min(1, v)); }
  function autoPhase(){ var d = new Date(), h = d.getHours() + d.getMinutes() / 60;
    return (h >= 5 && h < 8) ? 'dawn' : (h >= 8 && h < 17) ? 'day' : (h >= 17 && h < 20) ? 'dusk' : 'night'; }
  var phase = autoPhase(), auto = true, barEl = null;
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
  function tr(c, dh, ds, dl, mixHex, mixK){
    var c2 = c.clone(), h = {}; c2.getHSL(h);
    c2.setHSL((h.h + dh + 1) % 1, c01(h.s * ds), c01(h.l * dl));
    if (mixHex != null && mixK) c2.lerp(new G.Color(mixHex), mixK);
    return c2;
  }
  // —— 星野：700 颗，绕相机穹顶，夜里轻闪 ——
  var SN = 700, sPos = new Float32Array(SN * 3);
  for (var i = 0; i < SN; i++){
    var a = Math.random() * Math.PI * 2, e = Math.asin(0.06 + Math.random() * 0.92), R = 150;
    sPos[i*3] = Math.cos(a) * Math.cos(e) * R; sPos[i*3+1] = Math.sin(e) * R; sPos[i*3+2] = Math.sin(a) * Math.cos(e) * R;
  }
  var sGeo = new G.BufferGeometry(); sGeo.setAttribute('position', new G.BufferAttribute(sPos, 3));
  var sMat = new G.PointsMaterial({ color:0xffffff, size:1.05, transparent:true, opacity:0.85, depthWrite:false, sizeAttenuation:true, fog:false });
  var stars = new G.Points(sGeo, sMat); stars.frustumCulled = false; stars.visible = false; stars.renderOrder = 2; scene.add(stars);
  // —— 月：月牙 + 月晕 ——
  function makeMoonTex(){
    var cv = document.createElement('canvas'); cv.width = cv.height = 128; var c2 = cv.getContext('2d');
    var gr = c2.createRadialGradient(64, 64, 0, 64, 64, 64);
    gr.addColorStop(0, 'rgba(255,253,238,1)'); gr.addColorStop(0.34, 'rgba(255,250,228,1)'); gr.addColorStop(0.44, 'rgba(246,244,228,0.75)');
    gr.addColorStop(0.62, 'rgba(200,215,255,0.16)'); gr.addColorStop(0.82, 'rgba(180,200,255,0.05)'); gr.addColorStop(1, 'rgba(170,190,255,0)');
    c2.fillStyle = gr; c2.beginPath(); c2.arc(64, 64, 64, 0, 6.2832); c2.fill();
    c2.globalCompositeOperation = 'destination-out'; c2.beginPath(); c2.arc(84, 50, 34, 0, 6.2832); c2.fill(); c2.globalCompositeOperation = 'source-over';
    var t = new G.CanvasTexture(cv); if (G.SRGBColorSpace) t.colorSpace = G.SRGBColorSpace; return t;
  }
  var mtx = makeMoonTex();
  var moonMat = new G.SpriteMaterial({ map:mtx, color:0xfbf7e4, transparent:true, opacity:0.98, depthWrite:false, fog:false });
  var moonHaloMat = new G.SpriteMaterial({ map:mtx, color:0xa9c0ff, transparent:true, opacity:0.22, depthWrite:false, blending:G.AdditiveBlending, fog:false });
  var moonSp = new G.Sprite(moonMat), moonHalo = new G.Sprite(moonHaloMat);
  moonSp.renderOrder = 7; moonHalo.renderOrder = 6; moonSp.visible = moonHalo.visible = false; scene.add(moonHalo); scene.add(moonSp);
  var MOFF = [33, 26, -90];
  // —— 叠在天候之后：按当前 phase 改天光/雾/灯/云色，并布星月 ——
  function onTop(){
    var k = Seasons.key();
    if (!k || k === 'rain'){ moonSp.visible = moonHalo.visible = stars.visible = false; return; }
    var nb = Weather.baseline(); if (!nb) return;
    var se = Seasons.cur(), wx = Weather.cur(), dkZ = !!nb.dark, p = phase;
    var over = (wx === 'overcast' || wx === 'rain' || wx === 'snow');
    var night = (p === 'night');
    moonSp.visible = moonHalo.visible = (night && !over);
    stars.visible = (night && !over);
    if (dkZ){
      // ===== 夜底场景（城镇/异域） =====
      if (night) return;   // 夜：Seasons 夜景 + 天候已叠好
      var sk2 = (p === 'day') ? { top:0x5a8fd0, bot:0xd2e4f4 } : (p === 'dawn' ? { top:0x7a72b4, bot:0xf6c28c } : { top:0x56488a, bot:0xf09a60 });
      if (nb.skyTop && nb.skyBot){
        var tC = tr(nb.skyTop, 0, 1, 1, sk2.top, p === 'day' ? 0.66 : 0.58);
        var bC = tr(nb.skyBot, 0, 1, 1, sk2.bot, p === 'day' ? 0.78 : 0.68);
        if (p === 'day'){ tC = tr(tC, 0, 1, 1.16, null, 0); bC = tr(bC, 0, 1, 1.12, null, 0); }
        scene.background = skyTexture(k + ':dn:' + p + ':' + se + ':' + wx, bC, tC);
      }
      if (scene.fog && nb.fog){
        scene.fog.color.copy(nb.fog).lerp(new G.Color(p === 'day' ? 0xcbd8ea : (p === 'dawn' ? 0xe8c4a2 : 0xe09a72)), p === 'day' ? 0.72 : 0.56);
        scene.fog.density = nb.fogD * (p === 'day' ? 0.80 : 1.0);
      }
      ambientLight.color.copy(nb.amb).lerp(new G.Color(p === 'day' ? 0xf2f5fb : 0xffd8b8), p === 'day' ? 0.62 : 0.42);
      ambientLight.intensity = nb.ambI * (p === 'day' ? 1.20 : 0.92);
      moon.color.copy(nb.moon).lerp(new G.Color(p === 'day' ? 0xfff1dc : (p === 'dawn' ? 0xffc890 : 0xff9e62)), p === 'day' ? 0.86 : 0.76);
      moon.intensity = nb.moonI * (p === 'day' ? 2.15 : (p === 'dawn' ? 1.25 : 1.05));
      moon.position.copy(nb.moonPos).add(new G.Vector3(p === 'day' ? -3 : -5, p === 'day' ? 7 : 1.2, -2.4));
      rim.color.copy(nb.rim); rim.intensity = nb.rimI * (p === 'day' ? 1.05 : 1.22);
      try { Weather.sunOverride(p === 'day' ? { off:[26, 26, -90], core:0xfff6e0, halo:0xffe2b0, op:0.85, haloOp:0.3, s:20 } : (p === 'dawn' ? { off:[-29, 2.6, -88], core:0xffd9a0, halo:0xff9a5a, op:0.95, haloOp:0.45, s:20 } : { off:[-30, 1.8, -88], core:0xffb870, halo:0xff6a3a, op:1.0, haloOp:0.52, s:24 })); } catch(e){}
      if (p !== 'day'){ try { Weather.cloudMat.color.lerp(new G.Color(p === 'dawn' ? 0xffc49a : 0xffa47a), 0.42); } catch(e){} }
      return;
    }
    // ===== 亮景 =====
    if (p === 'day'){ try { Weather.sunOverride(null); } catch(e){} return; }
    var csk = readSky() || { top:nb.skyTop, bot:nb.skyBot };
    if (csk && csk.top && csk.bot){
      var t3, b3;
      if (p === 'dawn'){ t3 = new G.Color(0x5f78c0).lerp(csk.top, over ? 0.55 : 0.16); b3 = new G.Color(0xffb47a).lerp(csk.bot, over ? 0.55 : 0.14); }
      else if (p === 'dusk'){ t3 = new G.Color(0x403a78).lerp(csk.top, over ? 0.55 : 0.16); b3 = new G.Color(0xff9a52).lerp(csk.bot, over ? 0.55 : 0.14); }
      else { t3 = new G.Color(0x091026).lerp(csk.top, over ? 0.14 : 0.055); b3 = new G.Color(0x18264a).lerp(csk.bot, over ? 0.14 : 0.055); }
      scene.background = skyTexture(k + ':dn:' + p + ':' + se + ':' + wx, b3, t3);
    }
    if (scene.fog){
      if (p === 'night'){ scene.fog.color.lerp(new G.Color(0x16223c), 0.60); scene.fog.density *= 1.22; }
      else if (p === 'dawn'){ scene.fog.color.lerp(new G.Color(0xf6c8a2), 0.36); scene.fog.density *= 1.10; }
      else { scene.fog.color.lerp(new G.Color(0xf0a278), 0.44); scene.fog.density *= 1.15; }
    }
    if (p === 'night'){
      ambientLight.color.lerp(new G.Color(0x8fa6d8), 0.55); ambientLight.intensity *= 0.30;
      moon.color.setHex(0x9fb8ff); moon.intensity = nb.moonI * 0.34;
      moon.position.copy(nb.moonPos).add(new G.Vector3(2.5, 8, -4));
      rim.color.lerp(new G.Color(0x7f9cff), 0.7); rim.intensity *= 0.80;
      try { Weather.sunOverride(null); } catch(e){}
    } else if (p === 'dawn'){
      ambientLight.color.lerp(new G.Color(0xffd6b4), 0.46); ambientLight.intensity *= 0.86;
      moon.color.lerp(new G.Color(0xffb070), 0.8); moon.intensity = nb.moonI * 0.86;
      moon.position.copy(nb.moonPos).add(new G.Vector3(-5, 0.9, -2.2));
      rim.color.lerp(new G.Color(0xffa060), 0.6); rim.intensity *= 1.28;
      try { Weather.sunOverride({ off:[-29, 2.6, -88], core:0xffd9a0, halo:0xff9a5a, op:0.95, haloOp:0.45, s:20 }); } catch(e){}
    } else {
      ambientLight.color.lerp(new G.Color(0xffc2a0), 0.52); ambientLight.intensity *= 0.74;
      moon.color.lerp(new G.Color(0xff9a5c), 0.85); moon.intensity = nb.moonI * 0.72;
      moon.position.copy(nb.moonPos).add(new G.Vector3(-5.5, 0.4, -2.5));
      rim.color.lerp(new G.Color(0xff7a3a), 0.7); rim.intensity *= 1.45;
      try { Weather.sunOverride({ off:[-30, 1.8, -88], core:0xffb870, halo:0xff6a3a, op:1.0, haloOp:0.52, s:24 }); } catch(e){}
    }
    if (p === 'dawn' || p === 'dusk'){ try { Weather.cloudMat.color.lerp(new G.Color(p === 'dawn' ? 0xffc49a : 0xffa47a), 0.42); } catch(e){} }
    if (p === 'night'){
      // 夜里换飞物：夏夜流萤；春/秋/冬的落瓣落叶与雪，量少一点
      try {
        var se2 = Seasons.cur(), wx2 = Weather.cur();
        if (wx2 === 'clear' || wx2 === 'warm' || wx2 === 'sun' || wx2 === 'wind'){
          if (se2 === 'summer') Amb.style({ c:0xfff2a8, s:0.17, op:0.95, mode:'float', sp:0.26, k:0.5 });
          else if (se2 === 'spring') Amb.style({ c:0xffd9e6, s:0.14, op:0.72, mode:'fall', sp:0.30, k:0.5 });
          else if (se2 === 'autumn') Amb.style({ c:0xffb24a, s:0.18, op:0.72, mode:'fall', sp:0.40, k:0.55 });
          else Amb.style({ c:0xffffff, s:0.20, op:0.85, mode:'fall', sp:0.42, k:1.25 });
        }
      } catch(e){}
    }
  }
  function update(dt, t){
    if (auto){ var ap = autoPhase(); if (ap !== phase) setPhase(ap, true, true); }
    var zk = Seasons.key(); if (!zk || zk === 'rain'){ if (stars.visible || moonSp.visible){ stars.visible = moonSp.visible = moonHalo.visible = false; } return; }
    if (stars.visible){
      stars.position.copy(camera.position); stars.rotation.y = t * 0.006;
      sMat.opacity = 0.72 + 0.16 * Math.sin(t * 1.6);
    }
    if (moonSp.visible){
      moonSp.position.set(camera.position.x + MOFF[0], camera.position.y + MOFF[1], camera.position.z + MOFF[2]);
      moonHalo.position.copy(moonSp.position);
      moonSp.scale.setScalar(13 + Math.sin(t * 0.8) * 0.6); moonHalo.scale.setScalar(46 + Math.sin(t * 0.8) * 1.6);
      moonHaloMat.opacity = 0.20 + Math.sin(t * 1.1) * 0.04;
    }
  }
  function setPhase(p, silent, keepAuto){
    if (ORDER.indexOf(p) < 0) p = autoPhase();
    phase = p; if (!keepAuto) auto = false;
    try {
      var w = Weather.cur();
      if (p === 'night' && (w === 'warm' || w === 'sun')) Weather.setWeather('clear', true);
      Weather.refresh();
    } catch(e){}
    updateBar();
    if (!silent && typeof setBubble === 'function') setBubble('<b>' + INFO[p].n + '</b> · ' + INFO[p].tip, 2600);
  }
  function next(){ setPhase(ORDER[(ORDER.indexOf(phase) + 1) % 4]); }
  function setAuto(){
    auto = true; var p = autoPhase(); phase = p;
    try { Weather.refresh(); } catch(e){}
    updateBar();
    if (typeof setBubble === 'function') setBubble('<b>' + INFO[p].n + '</b> · ' + INFO[p].tip + '（随现实：晨5-8 昼8-17 暮17-20 夜20-5）', 2600);
  }
  function buildBar(){
    var css = document.createElement('style');
    css.textContent = '#dnBar{position:fixed;left:50%;top:110px;transform:translateX(-50%);z-index:23;display:flex;gap:5px;pointer-events:auto}' +
      '#dnBar button{padding:3px 9px;font-size:11px;border-radius:999px;letter-spacing:.5px;cursor:pointer;background:rgba(16,20,38,.66);color:#e4e8f8;border:1px solid rgba(190,200,240,.32);backdrop-filter:blur(6px);font-family:inherit;text-shadow:0 1px 2px rgba(0,0,0,.5);white-space:nowrap}' +
      '#dnBar button.on{background:rgba(170,160,255,.30);border-color:rgba(186,178,255,.92);color:#e9e6ff;font-weight:700;box-shadow:0 0 10px rgba(160,150,255,.30)}' +
      '#dnBar button.auto{opacity:.72;font-size:10px;padding:3px 7px}' +
      '#zoneBar{max-width:min(56vw,680px)!important;gap:2px!important}' +
      '#zoneBar button{padding:6px 9px!important;letter-spacing:.5px!important}' +
      '@media(max-width:1180px){#zoneBar{max-width:min(50vw,600px)!important}#zoneBar button{padding:6px 7px!important;font-size:11.5px!important}}' +
      '@media(max-width:820px){#zoneBar{max-width:none!important}#zoneBar button{padding:0 10px!important}}';
    document.head.appendChild(css);
    barEl = document.createElement('div'); barEl.id = 'dnBar';
    ORDER.forEach(function(p){ var b = document.createElement('button'); b.textContent = INFO[p].n; b.dataset.p = p; b.title = INFO[p].tip;
      b.addEventListener('click', function(){ setPhase(p); }); barEl.appendChild(b); });
    var a = document.createElement('button'); a.textContent = '随现实'; a.dataset.p = '_auto'; a.className = 'auto'; a.title = '按当前现实时间定昼夜：晨5-8 昼8-17 暮17-20 夜20-5';
    a.addEventListener('click', function(){ setAuto(); }); barEl.appendChild(a);
    document.body.appendChild(barEl);
  }
  function updateBar(){
    if (!barEl) return;
    Array.prototype.forEach.call(barEl.children, function(b){ var p = b.dataset.p;
      b.className = (p === '_auto' ? 'auto ' : '') + ((p === '_auto') ? (auto ? 'on' : '') : (!auto && p === phase ? 'on' : '')); });
  }
  buildBar(); updateBar();
  return { update:update, onTop:onTop, setPhase:setPhase, next:next, setAuto:setAuto, order:ORDER,
    cur:function(){ return phase; }, auto:function(){ return auto; }, info:function(){ return INFO[phase]; }, isDark:function(){ return phase === 'night'; },
    state:function(){ return { phase:phase, auto:auto, zone:Seasons.key(), dark:phase === 'night', stars:stars.visible, moon:moonSp.visible }; },
    probe:function(){ var o = { fogD:(scene.fog && scene.fog.density != null) ? +scene.fog.density.toFixed(5) : null, ambI:+ambientLight.intensity.toFixed(3), moonI:+moon.intensity.toFixed(3),
        moonX:+moon.position.x.toFixed(2), moonY:+moon.position.y.toFixed(2), amb:ambientLight.color.getHexString(), stars:stars.visible, moon:moonSp.visible };
      var sk = readSky(); if (sk){ o.skyTop = sk.top.getHexString(); o.skyBot = sk.bot.getHexString(); } return o; } };
})();
var _wfD = World.frame;
World.frame = function(dt, t){ _wfD(dt, t); DayNight.update(dt, t); };

"""
MARK = "// ---------- 状态 ----------"
assert s.count(MARK) == 1, 'MISS MARK'
s = s.replace(MARK, DAYNIGHT + MARK, 1)

# ==================== 3. 新场景「湖畔」 ====================
LAKE = r"""
    // ---------- 12. 湖畔（v4.2 新增）：静水栈桥 · 荷叶荷花 · 芦苇垂柳 · 野鸭远山 ----------
    function zLake(root, api){
      ground(root, 220, 220, 0x566f48, -30);
      var bank = put(root, new G.CircleGeometry(27, 36), mat(0x6f8f5a), 0, 0.02, -18); bank.rotation.x = -Math.PI / 2;
      var w = water(root, 44, 34, 0, 0.07, -21, 0x3f86a6, 14, 12);
      var i;
      // 湖心小岛 + 岛树
      put(root, new G.CylinderGeometry(3.4, 4.0, 0.55, 14), mat(0x8a7a55), 3, 0.27, -27);
      put(root, new G.CylinderGeometry(3.0, 3.3, 0.14, 14), mat(0x6aa05a), 3, 0.58, -27);
      tree(root, 3, -27, 3.2, 0x3f7a4a, 0x4f8f55);
      // 栈桥：从近岸探进湖里（12 块木板 + 一排木桩）
      for (i = 0; i < 12; i++){
        put(root, new G.BoxGeometry(2.0, 0.10, 1.52), mat(0x9a7a52), 0, 0.40, 2.6 - i * 1.5);
        if (i % 3 === 0){ put(root, new G.CylinderGeometry(0.09, 0.11, 0.9, 6), mat(0x6a5236), -0.92, 0.25, 2.6 - i * 1.5); put(root, new G.CylinderGeometry(0.09, 0.11, 0.9, 6), mat(0x6a5236), 0.92, 0.25, 2.6 - i * 1.5); }
      }
      put(root, new G.BoxGeometry(2.2, 0.10, 1.3), mat(0x8a6c48), 0, 0.42, -14.6);
      // 荷叶 + 荷花
      var pads = [], lotuses = [];
      for (i = 0; i < 34; i++){
        var lx = rnd(-17, 17), lz = rnd(-35, -8);
        if (Math.abs(lx) < 2.8 && lz > -16) continue;
        if (Math.hypot(lx - 3, lz + 27) < 5.4) continue;
        var pd = put(root, new G.CircleGeometry(rnd(0.55, 1.05), 10, 0.25, 5.6), mat(0x4d8a52), lx, 0.115, lz);
        pd.rotation.x = -Math.PI / 2; pd.rotation.z = rnd(0, 3);
        pads.push({ m:pd, ph:rnd(0, 6.28), y:0.115, rz:pd.rotation.z });
        if (i % 4 === 0){
          var fl2 = grp(root, lx + rnd(-0.2, 0.2), 0.13, lz + rnd(-0.2, 0.2));
          for (var pi = 0; pi < 6; pi++){
            var pt2 = put(fl2, new G.SphereGeometry(0.16, 6, 5), mat(0xf7b3c9), Math.cos(pi / 6 * 6.2832) * 0.16, 0.2, Math.sin(pi / 6 * 6.2832) * 0.16);
            pt2.scale.set(1, 1.25, 0.7);
          }
          put(fl2, new G.SphereGeometry(0.10, 6, 5), mat(0xffe08a), 0, 0.26, 0);
          lotuses.push({ g:fl2, ph:rnd(0, 6.28) });
        }
      }
      // 芦苇丛：两岸各一排，风来齐摇
      var reeds = [];
      [[-11, -3, 12], [11.5, -4, 12], [-15.5, -14, 9], [15.5, -15, 9]].forEach(function(q){
        for (var k = 0; k < q[2]; k++){
          var rg = grp(root, q[0] + rnd(-1.6, 1.6), 0, q[1] - k * 1.15 + rnd(-0.4, 0.4));
          var hh = rnd(1.3, 2.3);
          put(rg, new G.CylinderGeometry(0.025, 0.045, hh, 5), mat(0x6f8f4a), 0, hh / 2, 0);
          put(rg, new G.CylinderGeometry(0.06, 0.075, 0.34, 5), mat(0x8a6a3a), 0, hh + 0.1, 0);
          rg.rotation.y = rnd(0, 3); rg.userData = { ph:rnd(0, 6.28), base:rnd(0.85, 1.15) };
          reeds.push(rg);
        }
      });
      // 岸边垂柳：四株
      [[-17, -8, 3.6], [17, -9, 3.4], [-18, 3, 3.2], [18, 4, 3.0]].forEach(function(q){ tree(root, q[0], q[1], q[2], 0x3f7a4a, 0x4f8f55); });
      // 野鸭三只：绕湖慢慢划水，身后拖一道短痕
      var ducks = [];
      [[0, 1.15, 0.0, 11], [1, 6.2, 0.7, 13], [2, 3.6, 0.4, 9]].forEach(function(q){
        var dg = grp(root, 0, 0.10, 0);
        put(dg, new G.SphereGeometry(0.42, 10, 7), mat(0x5a4636), 0, 0.24, 0).scale.set(1.25, 0.78, 0.82);
        put(dg, new G.SphereGeometry(0.22, 8, 6), mat(0x4a6a52), 0, 0.52, -0.30);
        put(dg, new G.CylinderGeometry(0.095, 0.12, 0.24, 8), mat(0x3f6a4a), 0, 0.66, -0.36);
        put(dg, new G.SphereGeometry(0.16, 10, 8), mat(0x3f6a4a), 0, 0.83, -0.42);
        put(dg, new G.BoxGeometry(0.22, 0.06, 0.11), mat(0xe8a03a), 0, 0.80, -0.60);
        var wake = put(root, new G.PlaneGeometry(0.5, 2.8), new G.MeshBasicMaterial({ color:0xffffff, transparent:true, opacity:0.16, depthWrite:false }), 0, 0.105, 0);
        wake.rotation.x = -Math.PI / 2;
        ducks.push({ g:dg, w:wake, cx:q[0] - 1, cz:-24 + q[2], rx:q[3], rz:q[3] * 0.55, a:q[1], sp:0.16 + q[0] * 0.03 });
      });
      // 远山
      var mAngs = [-1.08, -0.74, -0.36, 0.02, 0.40, 0.78];
      for (i = 0; i < mAngs.length; i++){
        var ang = mAngs[i], R2 = rnd(46, 64), mh = rnd(9, 24), mr = rnd(8, 15);
        put(root, new G.ConeGeometry(mr, mh, 7), mat(i % 2 ? 0x4c6053 : 0x3e5347), Math.sin(ang) * R2 + rnd(-3, 3), mh / 2 - 0.2, -22 - Math.cos(ang) * R2);
        if (mh > 19) put(root, new G.ConeGeometry(mr * 0.33, mh * 0.26, 7), mat(0xf3f7fb), Math.sin(ang) * R2, mh - mh * 0.13, -22 - Math.cos(ang) * R2);
      }
      api.upd = function(dt, t){
        w.userData.wave(t, 0.07, 0.8);
        var wk = 1; try { wk = Weather.windK(t); } catch(e){}
        for (var a = 0; a < reeds.length; a++){ var u = reeds[a].userData; reeds[a].rotation.z = Math.sin(t * 1.35 + u.ph) * 0.085 * wk * u.base; reeds[a].rotation.x = Math.cos(t * 1.1 + u.ph) * 0.04 * wk; }
        for (var b = 0; b < pads.length; b++){ var u2 = pads[b]; u2.m.rotation.z = u2.rz + Math.sin(t * 0.9 + u2.ph) * 0.18; u2.m.position.y = u2.y + Math.sin(t * 1.3 + u2.ph) * 0.016; }
        for (var c = 0; c < lotuses.length; c++){ lotuses[c].g.position.y = 0.13 + Math.sin(t * 1.3 + lotuses[c].ph) * 0.02; lotuses[c].g.rotation.y = Math.sin(t * 0.5 + lotuses[c].ph) * 0.3; }
        ducks.forEach(function(d){
          d.a += dt * d.sp;
          var x = d.cx + Math.cos(d.a) * d.rx, z = d.cz + Math.sin(d.a) * d.rz;
          var vx = -Math.sin(d.a) * d.rx, vz = Math.cos(d.a) * d.rz, vl = Math.sqrt(vx * vx + vz * vz) || 1;
          d.g.position.set(x, 0.10 + Math.sin(t * 2.1 + d.a * 3) * 0.025, z);
          d.g.rotation.y = Math.atan2(Math.sin(d.a) * d.rx, -Math.cos(d.a) * d.rz);
          d.w.position.set(x - vx / vl * 1.55, 0.105, z - vz / vl * 1.55);
          d.w.rotation.x = -Math.PI / 2; d.w.rotation.z = -Math.atan2(vx, vz);
          d.w.material.opacity = 0.10 + 0.06 * Math.sin(t * 2 + d.a);
        });
      };
      api.desc = '湖畔：一汪静水映着天光，荷叶田田，芦苇在岸；野鸭划开波纹，风过时满湖轻响。';
    }

"""
LKMARK = "    // ---------- 注册 ----------"
assert s.count(LKMARK) == 1, 'MISS LKMARK'
s = s.replace(LKMARK, LAKE + LKMARK, 1)

OLDMZ = "    makeZone('temple', '祠堂', zTemple, { sky:{ bg:0xf0cfa0, skyTop:0x2c4a7c, fog:0xd9c8ae, fogD:0.0075, amb:0xf2e4cc, ambI:1.0, moonI:1.25, rimI:0.45, moonC:0xffd9a0 }, start:{ x:0, z:7.5, yaw:Math.PI }, bound:{ x0:-16, x1:16, z0:-23.5, z1:10 } });"
assert s.count(OLDMZ) == 1, 'MISS temple makeZone'
s = s.replace(OLDMZ, OLDMZ + "\n    makeZone('lake', '湖畔', zLake, { sky:{ bg:0xb4d8ec, skyTop:0x3f7fc4, fog:0xbcd8e6, fogD:0.006, amb:0xe6f0f4, ambI:1.06, moonI:1.32, rimI:0.25 }, start:{ x:0, z:8, yaw:Math.PI }, bound:{ x0:-15, x1:15, z0:-1, z1:10 } });", 1)

# Amb DEFS + ZDESC
OLDAMB = "      temple:   { n:70,  c:0xffe0b8, s:0.12, op:0.75, mode:'fall',  sp:0.40, area:[-14,14,0.3,7,-24,10] }\n    };"
NEWAMB = "      temple:   { n:70,  c:0xffe0b8, s:0.12, op:0.75, mode:'fall',  sp:0.40, area:[-14,14,0.3,7,-24,10] },\n      lake:     { n:90,  c:0xd8ff9a, s:0.13, op:0.85, mode:'float', sp:0.35, area:[-16,16,0.5,6,-30,9] }\n    };"
assert s.count(OLDAMB) == 1, 'MISS amb defs'
s = s.replace(OLDAMB, NEWAMB, 1)

OLDZ = "exotic:'双月照岩', temple:'耕读传家' };"
NEWZ = "exotic:'双月照岩', temple:'耕读传家', lake:'一湖映四时' };"
assert s.count(OLDZ) == 1, 'MISS zdesc'
s = s.replace(OLDZ, NEWZ, 1)

# PAL 加湖畔岸地
OLDP = "    0x6d8a4e:[0x86a85a,0x5f8542,0xb39a52,0xe8eef2],   // 乡道地表"
NEWP = OLDP + "\n    0x6f8f5a:[0x7aa864,0x5f8f4c,0xb39a52,0xe8eef2],   // 湖畔岸地"
assert s.count(OLDP) == 1, 'MISS pal'
s = s.replace(OLDP, NEWP, 1)

# ==================== 4. 按键 U / 导出 / 标题 / 键位提示 ====================
OLDKEY = "    if (e.key.toLowerCase() === 'y' && !e.repeat){ if (typeof Weather !== 'undefined') Weather.next(); }"
assert s.count(OLDKEY) == 1
s = s.replace(OLDKEY, OLDKEY + "\n    if (e.key.toLowerCase() === 'u' && !e.repeat){ if (typeof DayNight !== 'undefined') DayNight.next(); }", 1)

OLDEXP = "window.__dao.Weather = Weather; window.__dao.Seasons = Seasons;"
assert s.count(OLDEXP) == 1
s = s.replace(OLDEXP, "window.__dao.DayNight = DayNight; " + OLDEXP, 1)

OLDT = "<title>道 · 万象世界 v4.1（四时天候 · 春夏秋冬 × 晴雨风雪阴 · 角色重构"
assert s.count(OLDT) == 1
s = s.replace(OLDT, "<title>道 · 万象世界 v4.2（昼夜晨暮 · 四时天候 × 晨昼暮夜 · 十三景·湖畔 · 角色重构", 1)

OLDK = "['拖动','转视角'],['Tab','切换世界']];"
assert s.count(OLDK) == 1
s = s.replace(OLDK, "['拖动','转视角'],['Tab','切换世界'],['T','四时'],['Y','天候'],['U','时辰']];", 1)

io.open(dst, 'w', encoding='utf-8', newline='').write(s)
b = s.encode('utf-8')
print('WROTE', dst, len(b), hashlib.md5(b).hexdigest())