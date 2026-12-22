# -*- coding: utf-8 -*-
# v4.3「实时生态 · 形象随生态」构建脚本：读 万象世界_v42.html（同目录基线副本）→ 写 万象世界_v43.html
# 做法：精确字符串替换 + assert count==1，改 JS 一律改本脚本再重建
import os, sys, io
D = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(D, '万象世界_v42.html')
DST = os.path.join(D, '万象世界_v43.html')
s = io.open(SRC, encoding='utf-8').read()

def rep(a, b, n=1):
    global s
    c = s.count(a)
    assert c == n, 'anchor count=%d (want %d): %r' % (c, n, a[:90])
    s = s.replace(a, b)

# ---------- 1. 标题 ----------
rep('<title>道 · 万象世界 v4.2（', '<title>道 · 万象世界 v4.3（实时生态 · 形象随生态 · ')

# ---------- 2. DayNight.autoPhase 接入 Live ----------
rep('''  function autoPhase(){ var d = new Date(), h = d.getHours() + d.getMinutes() / 60;
    return (h >= 5 && h < 8) ? 'dawn' : (h >= 8 && h < 17) ? 'day' : (h >= 17 && h < 20) ? 'dusk' : 'night'; }''',
'''  function autoPhase(){
    // v4.3：有实时生态时按真实日出日落分晨昼暮夜；否则退回固定钟点（晨5-8 昼8-17 暮17-20 夜20-5）
    if (typeof Live !== 'undefined' && Live && Live.phaseNow){ var lp = Live.phaseNow(); if (lp) return lp; }
    var d = new Date(), h = d.getHours() + d.getMinutes() / 60;
    return (h >= 5 && h < 8) ? 'dawn' : (h >= 8 && h < 17) ? 'day' : (h >= 17 && h < 20) ? 'dusk' : 'night'; }''')

# ---------- 3. Weather.autoWeather 接入 Live ----------
rep("  function autoWeather(se){ var w = AUTO[se] || 'clear'; if (nightNow() && (w === 'warm' || w === 'sun')) w = 'clear'; return w; }",
    "  function autoWeather(se){\n    if (typeof Live !== 'undefined' && Live && Live.wxNow){ var lw = Live.wxNow(se); if (lw){ if (nightNow() && (lw === 'warm' || lw === 'sun')) lw = 'clear'; return lw; } }\n    var w = AUTO[se] || 'clear'; if (nightNow() && (w === 'warm' || w === 'sun')) w = 'clear'; return w; }")

# ---------- 4. Weather.windK 叠加现实风力 ----------
rep("""    if (weather === 'wind' && t != null) w *= (0.82 + 0.26 * Math.sin(t * 1.7) + 0.16 * Math.sin(t * 3.1 + 1.2));
    return w;
  }
  function updateClouds(dt, t){""",
"""    if (weather === 'wind' && t != null) w *= (0.82 + 0.26 * Math.sin(t * 1.7) + 0.16 * Math.sin(t * 3.1 + 1.2));
    w *= (typeof Live !== 'undefined' && Live && Live.windMul) ? Live.windMul() : 1;   // v4.3：现实风力越大，云走/草摆越快
    return w;
  }
  function updateClouds(dt, t){""")

# ---------- 5. Weather.setAuto 加 silent 参数 ----------
rep("""  function setAuto(){
    auto = true; weather = autoWeather(Seasons.cur());
    if (curKey && curKey !== 'rain'){ apply(); } else { fxVisible(); }
    updateBar();
    if (typeof setBubble === 'function'){
      if (curKey === 'rain') setBubble('<b>雨隘</b> · 此处常年夜雨，天候自成一境', 2600);
      else setBubble('<b>' + INFO[weather].n + '</b> · ' + INFO[weather].tip + '（随天时：春润夏烈秋爽冬雪）', 2600);
    }
  }""",
"""  function setAuto(silent){
    auto = true; weather = autoWeather(Seasons.cur());
    if (curKey && curKey !== 'rain'){ apply(); } else { fxVisible(); }
    updateBar();
    if (!silent && typeof setBubble === 'function'){
      if (curKey === 'rain') setBubble('<b>雨隘</b> · 此处常年夜雨，天候自成一境', 2600);
      else setBubble('<b>' + INFO[weather].n + '</b> · ' + INFO[weather].tip + '（随天时：' + ((typeof Live !== 'undefined' && Live && Live.enabledOn && Live.enabledOn()) ? '随现实天候' : '春润夏烈秋爽冬雪') + '）', 2600);
    }
  }""")

# ---------- 6. DayNight.setAuto 加 silent + 现实说明 ----------
rep("""  function setAuto(){
    auto = true; var p = autoPhase(); phase = p;
    try { Weather.refresh(); } catch(e){}
    updateBar();
    if (typeof setBubble === 'function') setBubble('<b>' + INFO[p].n + '</b> · ' + INFO[p].tip + '（随现实：晨5-8 昼8-17 暮17-20 夜20-5）', 2600);
  }""",
"""  function setAuto(silent){
    auto = true; var p = autoPhase(); phase = p;
    try { Weather.refresh(); } catch(e){}
    updateBar();
    if (!silent && typeof setBubble === 'function') setBubble('<b>' + INFO[p].n + '</b> · ' + INFO[p].tip + '（随现实：' + ((typeof Live !== 'undefined' && Live && Live.enabledOn && Live.enabledOn()) ? '按真实日出日落分晨昼暮夜' : '晨5-8 昼8-17 暮17-20 夜20-5（点同步现实可接真实日出日落）') + '）', 2600);
  }""")

# ---------- 7. 插入 Live + EcoLook 模块 ----------
LIVE_JS = r'''
  // ==================== 实时生态 Live v1.0（v4.3）：现实钟点 · 真实日出日落 · 实时天气 · 温度风力 ====================
  // 取梅州（24.29N,116.12E,UTC+8）实时：Open-Meteo 实况天气 + NOAA 简化算法本地算日出日落；
  // 断网/离线自动退回本地估算（月均温 + 当季天候），不阻塞游戏。点顶栏「实时」条或按 I 开关同步。
  var Live = (function(){
    var G = THREE;
    var CITY = '梅州', LAT = 24.2886, LNG = 116.1176, TZ = 8;
    var API = 'https://api.open-meteo.com/v1/forecast?latitude=' + LAT + '&longitude=' + LNG +
      '&current=temperature_2m,weather_code,wind_speed_10m,is_day&daily=sunrise,sunset&timezone=Asia%2FShanghai&forecast_days=1';
    var MON_T = [13,15,18,23,27,29,30,30,28,25,20,15];   // 梅州月均温℃（离线估算）
    var enabled = true, online = false, src = 'offline', code = null, temp = null, wind = 8, isDayApi = null;
    var sunrise = 6.9, sunset = 17.6, sunriseStr = '--:--', sunsetStr = '--:--';
    var fetchAt = -1e9, fetching = false, booted = false, mock = null;
    var barEl = null, txtEl = null, clockAt = 0;
    function pad(n){ return (n < 10 ? '0' : '') + n; }
    function hhmm(h){ h = ((h % 24) + 24) % 24; var m = Math.round(h * 60); return pad(Math.floor(m / 60) % 24) + ':' + pad(m % 60); }
    function parseHM(v){ if (typeof v === 'number') return v; var p = String(v).split(':'); return (+p[0]) + (+p[1] || 0) / 60; }
    // —— NOAA 简化算法：给定日期算日出/日落（地方时，小时） ——
    function sunTimes(d){
      var N = Math.floor((Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) - Date.UTC(d.getFullYear(), 0, 0)) / 86400000);
      var lngH = LNG / 15, latR = LAT * Math.PI / 180, rad = Math.PI / 180;
      function one(isRise){
        var t = N + ((isRise ? 6 : 18) - lngH) / 24;
        var M = 0.9856 * t - 3.289, L = M + 1.916 * Math.sin(M * rad) + 0.020 * Math.sin(2 * M * rad) + 282.634;
        L = (L % 360 + 360) % 360;
        var RA = Math.atan(0.91764 * Math.tan(L * rad)) / rad; RA = (RA % 360 + 360) % 360;
        var Lq = Math.floor(L / 90) * 90, RAq = Math.floor(RA / 90) * 90; RA = (RA + (Lq - RAq)) / 15;
        var sinD = 0.39782 * Math.sin(L * rad), cosD = Math.cos(Math.asin(sinD));
        var cosH = (Math.cos(90.833 * rad) - sinD * Math.sin(latR)) / (cosD * Math.cos(latR));
        if (cosH > 1 || cosH < -1) return isRise ? 6 : 18;
        var H = isRise ? (360 - Math.acos(cosH) / rad) : (Math.acos(cosH) / rad);
        var T = H / 15 + RA - 0.06571 * t - 6.622, UT = ((T - lngH) % 24 + 24) % 24;
        return ((UT + TZ) % 24 + 24) % 24;
      }
      return { rise: one(true), set: one(false) };
    }
    // —— WMO 天气码 → 七候（clear/warm/sun/overcast/wind/rain/snow） ——
    function mapCode(c, se, wk){
      if (c == null) return null;
      if (c === 0) return se === 'summer' ? 'sun' : 'warm';
      if (c === 1) return 'warm';
      if (c === 2) return (wk >= 24 ? 'wind' : 'overcast');
      if (c === 3 || c === 45 || c === 48) return 'overcast';
      if ((c >= 51 && c <= 67) || (c >= 80 && c <= 82)) return (temp != null && temp <= 1) ? 'snow' : 'rain';
      if ((c >= 71 && c <= 77) || c === 85 || c === 86) return 'snow';
      if (c >= 95) return 'rain';
      return 'clear';
    }
    function hourNow(){ if (mock && mock.hour != null) return mock.hour; var d = new Date(); return d.getHours() + d.getMinutes() / 60 + d.getSeconds() / 3600; }
    function phaseAt(h){
      var h2 = ((h % 24) + 24) % 24, r = sunrise, s = sunset, w = 0.8;
      if (h2 >= r - w && h2 < r + w) return 'dawn';
      if (h2 >= r + w && h2 < s - w) return 'day';
      if (h2 >= s - w && h2 < s + w) return 'dusk';
      return 'night';
    }
    function phaseNow(){ return enabled ? phaseAt(hourNow()) : null; }
    function wxNow(se){
      if (!enabled) return null;
      if (mock && mock.weather) return mock.weather;
      if (code == null) return null;
      var w = mapCode(code, se, wind);
      if (w === 'warm' && wind >= 25) return 'wind';
      return w;
    }
    function windMul(){
      if (!enabled) return 1;
      var wk = (mock && mock.wind != null) ? mock.wind : wind;
      return 1 + Math.max(0, Math.min(0.9, (wk - 10) / 30));
    }
    function state(){
      var d = new Date(), h = hourNow(), se = 'spring';
      try { se = Seasons.cur(); } catch(e){}
      var wk = (mock && mock.wind != null) ? mock.wind : wind;
      return { enabled:enabled, online:online, src:src, city:CITY, tz:TZ,
        date:d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()),
        hhmm:hhmm(h), hour:+h.toFixed(2), sunrise:sunriseStr, sunset:sunsetStr, sunriseH:+sunrise.toFixed(2), sunsetH:+sunset.toFixed(2),
        phase:phaseNow(), code:code, temp:(temp != null ? Math.round(temp * 10) / 10 : null), wind:Math.round(wk * 10) / 10,
        windMul:+windMul().toFixed(2), isDay:isDayApi, mock:!!mock, season:se,
        weather:(mock && mock.weather) ? mock.weather : (code == null ? null : mapCode(code, se, wk)) };
    }
    function render(){
      if (!txtEl) return;
      var s = state();
      var wn = { dawn:'晨', day:'昼', dusk:'暮', night:'夜' };
      var wx = { clear:'晴', warm:'暖阳', sun:'烈日', overcast:'阴', wind:'风', rain:'雨', snow:'雪' };
      var wkey = (s.mock && mock.weather) ? mock.weather : (s.code == null ? null : mapCode(s.code, s.season, s.wind));
      var wstr = wkey ? (wx[wkey] || '—') : '—';
      var ph = s.phase ? wn[s.phase] : '手动';
      var srcTxt = s.mock ? '模拟' : (s.online ? '实时' : '本地估');
      txtEl.textContent = s.city + ' · ' + s.date.slice(5) + ' ' + s.hhmm + ' · ' + ph + ' · ' + wstr + ' ' + (s.temp != null ? s.temp + '℃' : '—') + ' · 风' + s.wind + 'km/h · 日出' + s.sunrise + ' 日落' + s.sunset + ' · ' + srcTxt + (s.enabled ? '' : '（手动）');
      if (barEl){
        barEl.className = (s.enabled ? '' : 'off ');
        barEl.title = '实时生态：现实钟点与真实日出日落定晨昼暮夜，实时天气/温度/风力定天候与风势，并驱动形象（伞/围巾/草帽/提灯）· 点此或按 I 开关同步';
        barEl.setAttribute('data-on', s.enabled ? '1' : '0');
        barEl.setAttribute('data-src', srcTxt);
      }
    }
    // 把现实时辰/天候推给游戏（只在对应「自动」开着时接手，不抢玩家的手动选择）
    function applyLive(force){
      if (!enabled) return;
      try {
        var p = phaseNow();
        if (p && (force || DayNight.auto())){
          if (!DayNight.auto()) DayNight.setAuto(true);
          else if (DayNight.cur() !== p) DayNight.setPhase(p, true, true);
        }
        var zk = Seasons.key();
        if (zk && zk !== 'rain' && (force || Weather.auto())){
          var w = Weather.autoWeather(Seasons.cur());
          if (!Weather.auto()) Weather.setAuto(true);
          else if (w && Weather.cur() !== w){ Weather.setWeather(w, true); Weather.setAuto(true); }
        }
        Weather.refresh();
      } catch(e){}
      render();
    }
    function fetchWeather(){
      if (fetching || mock || typeof fetch !== 'function') return;
      fetching = true;
      var ctl = null, to = null;
      try { ctl = new AbortController(); to = setTimeout(function(){ try { ctl.abort(); } catch(e){} }, 7000); } catch(e){}
      fetch(API, { signal: ctl ? ctl.signal : undefined, cache: 'no-store' }).then(function(r){ return r.json(); }).then(function(j){
        fetching = false; if (to) clearTimeout(to);
        var cur = j && j.current; if (!cur) throw new Error('no current');
        code = (cur.weather_code != null) ? +cur.weather_code : null;
        temp = (cur.temperature_2m != null) ? +cur.temperature_2m : null;
        wind = (cur.wind_speed_10m != null) ? +cur.wind_speed_10m : 8;
        isDayApi = (cur.is_day != null) ? cur.is_day : null;
        online = true; src = 'open-meteo';
        var dl = j.daily;
        if (dl && dl.sunrise && dl.sunset && dl.sunrise[0] && String(dl.sunrise[0]).indexOf('T') > 0){
          sunrise = parseHM(String(dl.sunrise[0]).split('T')[1]); sunset = parseHM(String(dl.sunset[0]).split('T')[1]);
        }
        sunriseStr = hhmm(sunrise); sunsetStr = hhmm(sunset);
        fetchAt = performance.now();
        if (enabled) applyLive(false); else render();
      }).catch(function(e){
        fetching = false; if (to) clearTimeout(to);
        online = false; src = 'offline';
        if (temp == null) temp = MON_T[new Date().getMonth()] || 18;
        render();
      });
    }
    function buildBar(){
      var css = document.createElement('style');
      css.textContent = '#liveBar{position:fixed;left:50%;top:142px;transform:translateX(-50%);z-index:23;display:flex;align-items:center;gap:7px;padding:3px 13px;border-radius:999px;pointer-events:auto;cursor:pointer;white-space:nowrap;background:rgba(14,22,34,.62);border:1px solid rgba(190,210,235,.30);backdrop-filter:blur(6px);color:#dbe6f2;font-size:11px;letter-spacing:.4px;text-shadow:0 1px 2px rgba(0,0,0,.5);user-select:none;font-family:inherit}' +
        '#liveBar .dot{display:inline-block;width:6px;height:6px;border-radius:50%;background:#7be08a;box-shadow:0 0 7px #7be08a;flex:0 0 auto}' +
        '#liveBar.off{opacity:.58}' +
        '#liveBar.off .dot{background:#8a93a6;box-shadow:none}' +
        '@media(max-width:820px){#liveBar{top:140px;font-size:10px;padding:2px 10px;max-width:94vw;overflow:hidden}}';
      document.head.appendChild(css);
      barEl = document.createElement('div'); barEl.id = 'liveBar';
      var dot = document.createElement('i'); dot.className = 'dot'; barEl.appendChild(dot);
      txtEl = document.createElement('span'); txtEl.id = 'liveTxt'; barEl.appendChild(txtEl);
      barEl.addEventListener('click', function(){ toggle(); });
      document.body.appendChild(barEl);
    }
    function refresh(){ if (!mock) fetchWeather(); applyLive(true); render(); }
    function setEnabled(v){
      enabled = !!v;
      if (enabled){
        refresh();
        if (typeof setBubble === 'function') setBubble('<b>实时生态 · 开</b> · 现实钟点/日出日落/天气已接入游戏与形象', 2600);
      } else {
        render();
        if (typeof setBubble === 'function') setBubble('<b>实时生态 · 关</b> · 改回固定钟点与当季天候', 2400);
      }
    }
    function toggle(){ setEnabled(!enabled); return enabled; }
    function setMock(m){
      mock = m ? JSON.parse(JSON.stringify(m)) : null;
      if (mock){
        if (mock.sunrise != null) sunrise = parseHM(mock.sunrise);
        if (mock.sunset != null) sunset = parseHM(mock.sunset);
        if (mock.temp != null) temp = mock.temp;
        if (mock.wind != null) wind = mock.wind;
        if (mock.weather != null) code = null;
        enabled = (mock.enabled != null) ? !!mock.enabled : true;   // 模拟场景默认开启同步
        online = false; src = 'mock';
      }
      sunriseStr = hhmm(sunrise); sunsetStr = hhmm(sunset);
      if (enabled) applyLive(true); else { try { Weather.refresh(); } catch(e){} }
      render();
      return state();
    }
    function tick(dt, t){
      if (!booted) return;
      var now = performance.now();
      if (now - clockAt > 1000){
        clockAt = now;
        try {
          if (enabled && DayNight.auto()){
            var p = phaseNow();
            if (p && p !== DayNight.cur()) DayNight.setPhase(p, true, true);
          }
          if (enabled && Weather.auto() && Seasons.key() !== 'rain'){
            var w = Weather.autoWeather(Seasons.cur());
            if (w && w !== Weather.cur()){ Weather.setWeather(w, true); Weather.setAuto(true); }
          }
        } catch(e){}
        render();
      }
      if (now - fetchAt > 600000) fetchWeather();   // 每 10 分钟拉一次实况
    }
    function init(){
      buildBar();
      try { var st = sunTimes(new Date()); sunrise = st.rise; sunset = st.set; } catch(e){}
      sunriseStr = hhmm(sunrise); sunsetStr = hhmm(sunset);
      temp = MON_T[new Date().getMonth()] || 18;
      booted = true;
      render();
      applyLive(true);
      fetchWeather();
    }
    init();
    return { city:CITY, state:state, phaseNow:phaseNow, wxNow:wxNow, windMul:windMul, enabledOn:function(){ return enabled; },
      toggle:toggle, setEnabled:setEnabled, refresh:refresh, fetchWeather:fetchWeather, setMock:setMock,
      tick:tick, mapCode:function(c, se, wk){ return mapCode(c, se || Seasons.cur(), wk != null ? wk : wind); }, sunTimes:function(d){ return sunTimes(d || new Date()); } };
  })();

  // ==================== 形象随生态 EcoLook v1.0（v4.3）：伞 · 围巾 · 草帽 · 提灯 ====================
  // 随现实天候/季节/时辰自动增减的随身物：雨雪撑伞（雨青雪朱）、冬寒围巾、夏日烈阳草帽、暮夜提灯。
  var EcoLook = (function(){
    var G = THREE, grp = new G.Group(); grp.visible = false; scene.add(grp);
    var M = {
      bamboo: new G.MeshStandardMaterial({ color:0x8a6a3a, roughness:0.8, metalness:0.05 }),
      paperR: new G.MeshStandardMaterial({ color:0x2f6f5e, roughness:0.62, metalness:0.04, side:G.DoubleSide, emissive:0x0c2018, emissiveIntensity:0.35 }),
      paperS: new G.MeshStandardMaterial({ color:0xb23a2e, roughness:0.62, metalness:0.04, side:G.DoubleSide, emissive:0x2a0a06, emissiveIntensity:0.35 }),
      rim: new G.MeshStandardMaterial({ color:0x3a2c1c, roughness:0.7 }),
      scarf: new G.MeshStandardMaterial({ color:0xc23a2e, roughness:0.9, metalness:0.0 }),
      scarfD: new G.MeshStandardMaterial({ color:0xa22c24, roughness:0.9 }),
      straw: new G.MeshStandardMaterial({ color:0xd8b56a, roughness:0.95 }),
      strawD: new G.MeshStandardMaterial({ color:0x9a6c36, roughness:0.9 }),
      lantBody: new G.MeshStandardMaterial({ color:0xffd28a, roughness:0.55, emissive:0xffa63c, emissiveIntensity:1.8 }),
      lantCap: new G.MeshStandardMaterial({ color:0x4a2e18, roughness:0.7 }),
      string: new G.MeshStandardMaterial({ color:0x2a1c12, roughness:0.9 })
    };
    function mesh(geo, mat, x, y, z){ var m = new G.Mesh(geo, mat); m.position.set(x || 0, y || 0, z || 0); return m; }
    // —— 油纸伞 ——
    var umbrella = new G.Group();
    var uShaft = mesh(new G.CylinderGeometry(0.013, 0.013, 1.30, 8), M.bamboo, 0, 0, 0);
    var uCanopy = mesh(new G.ConeGeometry(0.62, 0.24, 20, 1, true), M.paperR, 0, 0.50, 0);
    var uRim = mesh(new G.TorusGeometry(0.62, 0.012, 6, 24), M.rim, 0, 0.38, 0); uRim.rotation.x = Math.PI / 2;
    var uTip = mesh(new G.ConeGeometry(0.035, 0.10, 8), M.rim, 0, 0.67, 0);
    var uHandle = mesh(new G.CylinderGeometry(0.022, 0.022, 0.14, 8), M.rim, 0, -0.62, 0);
    umbrella.add(uShaft, uCanopy, uRim, uTip, uHandle);
    umbrella.position.set(0.16, 1.42, 0.05); umbrella.rotation.z = -0.10; umbrella.rotation.x = 0.05;
    // —— 红围巾 ——
    var scarf = new G.Group();
    var scRing = mesh(new G.TorusGeometry(0.148, 0.052, 10, 22), M.scarf, 0, 0, 0); scRing.rotation.x = Math.PI / 2;
    var scTail = mesh(new G.BoxGeometry(0.10, 0.44, 0.035), M.scarfD, -0.11, -0.25, 0.13); scTail.rotation.set(-0.12, 0, 0.07);
    var scTail2 = mesh(new G.BoxGeometry(0.085, 0.28, 0.03), M.scarf, 0.06, -0.17, 0.15); scTail2.rotation.set(-0.16, 0, -0.05);
    scarf.add(scRing, scTail, scTail2);
    scarf.position.set(0, 1.40, 0.005);
    // —— 草帽 ——
    var hat = new G.Group();
    var hBrim = mesh(new G.CylinderGeometry(0.40, 0.42, 0.022, 24), M.straw, 0, 0, 0);
    var hCrown = mesh(new G.CylinderGeometry(0.16, 0.195, 0.14, 20), M.straw, 0, 0.08, 0);
    var hBand = mesh(new G.TorusGeometry(0.193, 0.018, 6, 22), M.strawD, 0, 0.035, 0); hBand.rotation.x = Math.PI / 2;
    hat.add(hBrim, hCrown, hBand);
    hat.position.set(0, 1.70, -0.02); hat.rotation.x = -0.08;
    // —— 提灯（暖光点光源 + 轻摆） ——
    var lant = new G.Group();
    var lPole = mesh(new G.CylinderGeometry(0.012, 0.012, 0.48, 8), M.bamboo, 0, 0.10, 0); lPole.rotation.z = Math.PI / 2 - 0.22;
    var lStr = mesh(new G.CylinderGeometry(0.006, 0.006, 0.18, 6), M.string, 0.22, -0.04, 0);
    var lPivot = new G.Group(); lPivot.position.set(0.22, 0.0, 0);
    var lTop = mesh(new G.CylinderGeometry(0.055, 0.095, 0.045, 12), M.lantCap, 0, -0.14, 0);
    var lBody = mesh(new G.CylinderGeometry(0.085, 0.085, 0.17, 14), M.lantBody, 0, -0.25, 0);
    var lBot = mesh(new G.CylinderGeometry(0.085, 0.055, 0.04, 12), M.lantCap, 0, -0.355, 0);
    var lLight = new G.PointLight(0xffc46a, 2.4, 8.5, 1.7); lLight.position.set(0, -0.25, 0.14);
    lPivot.add(lTop, lBody, lBot, lLight);
    lant.add(lPole, lStr, lPivot);
    lant.position.set(0.16, 1.32, 0.06);
    grp.add(umbrella, scarf, hat, lant);

    var vis = { umbrella:false, scarf:false, hat:false, lantern:false };
    var lastChk = -1e9;
    function refresh(){
      var se = 'spring', wx = 'clear', ph = 'day', zk = '';
      try { se = Seasons.cur(); wx = Weather.cur(); ph = DayNight.cur(); zk = Seasons.key(); } catch(e){}
      var ws = { rain:false, snow:false }; try { ws = Weather.state(); } catch(e){}
      var rn = !!ws.rain || zk === 'rain', sn = !rn && !!ws.snow;
      var st = { temp:null }; try { st = Live.state(); } catch(e){}
      var cold = (se === 'winter') || (st.temp != null && st.temp <= 8);
      var sumHot = (se === 'summer') && (wx === 'sun' || wx === 'warm' || wx === 'wind' || wx === 'clear') && ph === 'day';
      var dark = (ph === 'night' || ph === 'dusk');
      vis.umbrella = rn || sn; vis.scarf = cold; vis.hat = sumHot && !rn && !sn; vis.lantern = dark;
      umbrella.visible = vis.umbrella; scarf.visible = vis.scarf; hat.visible = vis.hat; lant.visible = vis.lantern; lLight.visible = vis.lantern;
      uCanopy.material = sn ? M.paperS : M.paperR;
      grp.visible = vis.umbrella || vis.scarf || vis.hat || vis.lantern;
      return { umbrella:vis.umbrella, umbrellaMat: sn ? '朱红' : '青绿', scarf:vis.scarf, hat:vis.hat, lantern:vis.lantern };
    }
    function frame(dt, t){
      var now = performance.now();
      if (now - lastChk > 320){ lastChk = now; refresh(); }
      if (!grp.visible) return;
      grp.position.set(player.x, player.jy || 0, player.z + (player.ride ? 0.10 : 0));
      grp.rotation.y = look.yaw;
      var dy = (window.__use2D !== false) ? 0.15 : 0;      // 2D 立绘比 3D 模型高约 0.15
      scarf.position.y = 1.40 + dy;
      hat.position.y = 1.70 + dy * 1.45;
      umbrella.position.y = 1.42 + dy * 1.1;
      if (vis.umbrella) umbrella.rotation.z = -0.10 + Math.sin(t * 1.3) * 0.018;
      if (vis.lantern){ lPivot.rotation.z = Math.sin(t * 1.7) * 0.13; lPivot.rotation.x = Math.sin(t * 1.15 + 0.6) * 0.07; }
    }
    function probe(){
      return { grp:grp.visible, umbrella:vis.umbrella, umbrellaMat:(uCanopy.material === M.paperS ? '朱红' : '青绿'), scarf:vis.scarf, hat:vis.hat, lantern:vis.lantern,
        light:lLight.visible, lightI:+lLight.intensity.toFixed(2), pos:[+grp.position.x.toFixed(2), +grp.position.y.toFixed(2), +grp.position.z.toFixed(2)], yaw:+grp.rotation.y.toFixed(2) };
    }
    return { frame:frame, refresh:refresh, probe:probe, items:function(){ return { umbrella:vis.umbrella, scarf:vis.scarf, hat:vis.hat, lantern:vis.lantern }; } };
  })();

  var _wfLiv = World.frame;
  World.frame = function(dt, t){ _wfLiv(dt, t); Live.tick(dt, t); EcoLook.frame(dt, t); };
  window.__dao.Live = Live; window.__dao.EcoLook = EcoLook;
'''
rep("life:function(){ return Life.built(); } };",
    "life:function(){ return Life.built(); } };\n" + LIVE_JS)

# ---------- 8. 键盘 I ----------
rep("    if (e.key.toLowerCase() === 'u' && !e.repeat){ if (typeof DayNight !== 'undefined') DayNight.next(); }",
    "    if (e.key.toLowerCase() === 'u' && !e.repeat){ if (typeof DayNight !== 'undefined') DayNight.next(); }\n    if (e.key.toLowerCase() === 'i' && !e.repeat && typeof Live !== 'undefined'){ Live.toggle(); }")

# ---------- 9. 底部键位提示 ----------
rep("['U','时辰']];", "['U','时辰'],['I','同步现实']];")

io.open(DST, 'w', encoding='utf-8', newline='\n').write(s)
print('WROTE', DST, len(s.encode('utf-8')))