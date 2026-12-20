# -*- coding: utf-8 -*-
# v3.3 界面重做：ui-v33 —— 墨金玻璃 HUD + 界门/技能/角色/键位条重排 + 移动端布局修复（读 v32 写 v33）
import io

D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
s = io.open(D + '万象世界_v32.html', encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, ('count', s.count(a), a[:90])
    s = s.replace(a, b)


# 0) 标题
rep('道 · 万象世界 v3.2（怪物精模 · 超采样贴图 · 环境反射 · ', '道 · 万象世界 v3.3（界面重做 · 墨金玻璃 HUD · 移动端重排 · 怪物精模 · ')

CSS = r'''
<style id="ui-v33">
  /* ===== v3.3 界面重做：墨金玻璃 —— 深墨蓝玻璃 + 金线描边 + 宋体标题 + 统一 12px 圆角 ===== */
  :root { --gold:#ffd47a; --gold-hi:#ffe9bd; --gold-deep:#ffb45e; --jade:#8fe3c0; --ink:#0b111c; }

  /* ---- HUD 左上：品牌行 + 判据碎片大数字 + 金菱形碎片位 + 胶囊 chips ---- */
  .hud { left:18px; top:16px; padding:13px 16px 12px 18px; border-radius:16px; min-width:236px; max-width:420px;
    border:1px solid rgba(255,212,122,.22);
    background:linear-gradient(155deg, rgba(15,23,37,.94) 0%, rgba(9,14,24,.88) 55%, rgba(12,19,31,.91) 100%);
    box-shadow:0 14px 40px rgba(0,0,0,.46), inset 0 1px 0 rgba(255,255,255,.06);
    backdrop-filter:blur(12px) saturate(1.15); }
  .hud::before { content:'道 · 万 象 世 界'; display:block; font-family:"Noto Serif SC",serif; font-size:10.5px;
    letter-spacing:5px; color:var(--gold); opacity:.88; margin-bottom:7px; }
  .hud::after { content:''; position:absolute; left:20px; right:20px; top:-1px; height:1px; pointer-events:none;
    background:linear-gradient(90deg, transparent, rgba(255,212,122,.8) 20%, rgba(255,212,122,.18) 70%, transparent); }
  .hud .t { font-family:"Noto Serif SC",serif; font-size:11px; letter-spacing:5px; color:#a8bdd4; }
  .hud .v { display:flex; align-items:baseline; gap:7px; font-family:"Noto Serif SC",serif; font-size:22px; font-weight:400;
    line-height:1.05; margin-top:3px; color:rgba(226,238,255,.52); letter-spacing:1px; }
  .hud .v #shardN { font-size:40px; font-weight:700; color:#ffe1a3; letter-spacing:0;
    text-shadow:0 0 22px rgba(255,190,90,.38), 0 2px 0 rgba(0,0,0,.35); }
  .hud .v .of { font-size:22px; }
  .hud.free .t::before { content:'所在 · '; color:#7f93a8; letter-spacing:3px; }
  .hud.free .v #shardN, .hud.free .v .of { display:none; }
  .hud.free .v::after { content:'自由探索'; font-family:"Noto Serif SC",serif; font-size:24px; font-weight:700; letter-spacing:7px;
    color:#ffe1a3; line-height:1.25; text-shadow:0 0 22px rgba(255,190,90,.32), 0 2px 0 rgba(0,0,0,.35); }
  .hud.free .shardPips { display:none; }

  .shardPips { position:absolute; right:16px; top:58px; display:flex; gap:9px; }
  .shardPips i { width:11px; height:11px; transform:rotate(45deg); border-radius:2px;
    border:1px solid rgba(255,212,122,.55); background:rgba(255,212,122,.06); transition:background .3s, box-shadow .3s; }
  .shardPips i.on { background:linear-gradient(135deg,#fff0cf,#ffb85c); border-color:#ffe6b0;
    box-shadow:0 0 10px rgba(255,190,90,.75), 0 0 0 3px rgba(255,190,90,.14); }

  .hud .chips { display:flex; flex-wrap:wrap; gap:6px; margin-top:11px; padding-top:10px; max-width:100%;
    border-top:1px solid rgba(186,214,255,.12); font-size:0; line-height:0; letter-spacing:0; }
  .hud .chips span { position:relative; display:inline-flex; align-items:center; gap:5px; padding:4px 9px 4px 8px;
    border-radius:8px; font-size:11px; line-height:1.25; letter-spacing:.6px; white-space:nowrap; font-variant-numeric:tabular-nums;
    color:#bfe8d6; background:rgba(143,227,192,.08); border:1px solid rgba(143,227,192,.24); }
  .hud .chips span::before { content:''; width:5px; height:5px; border-radius:50%; background:currentColor; opacity:.85; flex:none; }
  .hud .chips span#mountChip { color:#a9e8cf; background:rgba(143,227,192,.09); border-color:rgba(143,227,192,.28); }
  .hud .chips span#hpChip { color:#ffc1b2 !important; border-color:rgba(255,160,140,.36) !important;
    background:linear-gradient(90deg, rgba(255,120,104,.34) var(--hp,100%), rgba(255,150,130,.07) var(--hp,100%)) !important; }
  .hud .chips span#monChip { color:#e2b1ff; background:rgba(190,140,255,.09); border-color:rgba(190,140,255,.28); }
  .hud .chips span#sndChip { color:#a6ccff; background:rgba(130,180,255,.09); border-color:rgba(130,180,255,.26); }
  .hud .chips span#relicChip { color:#ffe39a; background:rgba(255,212,122,.09); border-color:rgba(255,212,122,.30); }
  .hud .chips span#roleChip { color:var(--gold) !important; background:rgba(255,212,122,.14) !important; border-color:rgba(255,212,122,.50) !important; }
  .hud .chips span#bgmChip { color:#d5c8ff !important; background:rgba(180,160,255,.11) !important; border-color:rgba(190,170,255,.32) !important; }
  .hud .chips span#watchChip { color:#8095ab !important; background:rgba(120,140,165,.08) !important; border-color:rgba(120,140,165,.26) !important;
    font-size:10px; letter-spacing:.2px; }
  .hud .chips span#watchChip::before { background:#6f8499; }

  /* ---- 界门（场景栏）右上：宋体「界门」题签 + 金色药丸高亮 ---- */
  #zoneBar { left:auto; right:18px; top:16px; transform:none; justify-content:flex-end; gap:3px; padding:6px 8px 6px 4px;
    border-radius:16px; max-width:min(50vw,600px);
    background:linear-gradient(160deg, rgba(15,23,37,.92), rgba(9,14,24,.82)); border:1px solid rgba(255,212,122,.16);
    box-shadow:0 12px 32px rgba(0,0,0,.38), inset 0 1px 0 rgba(255,255,255,.05); backdrop-filter:blur(12px); }
  #zoneBar::before { content:'界门'; align-self:center; font-family:"Noto Serif SC",serif; font-size:11px; letter-spacing:4px;
    color:var(--gold); opacity:.9; padding:0 10px 0 10px; margin-right:3px; border-right:1px solid rgba(255,212,122,.25); }
  #zoneBar button { padding:6px 12px; border-radius:9px; border:none; background:transparent; color:#b9cbe0; font-size:12px;
    letter-spacing:1.5px; cursor:pointer; transition:background .18s, color .18s; }
  #zoneBar button:hover { background:rgba(255,212,122,.12); color:#fff3d9; }
  #zoneBar button.on { background:linear-gradient(180deg, rgba(255,212,122,.36), rgba(255,170,80,.14)); color:var(--gold-hi);
    box-shadow:inset 0 0 0 1px rgba(255,212,122,.62), 0 4px 16px rgba(255,180,90,.22); font-weight:600; }

  /* ---- 底部键位条：kbd 键帽 ---- */
  .tip { bottom:14px; padding:7px 14px; border-radius:12px; display:flex; flex-wrap:wrap; justify-content:center; gap:3px 9px;
    width:max-content; max-width:96vw; white-space:normal; overflow:visible; font-size:10.5px; color:#93a6bb; letter-spacing:.2px;
    background:linear-gradient(180deg, rgba(13,20,33,.74), rgba(8,12,20,.58)); border:1px solid rgba(186,214,255,.12);
    backdrop-filter:blur(8px); box-shadow:0 8px 24px rgba(0,0,0,.30); }
  .tip .h { display:inline-flex; align-items:center; gap:4px; white-space:nowrap; line-height:1.2; }
  .tip kbd { font-family:"Noto Sans SC",sans-serif; font-size:9.5px; padding:1.5px 5px; border-radius:4px; color:#ffe4ac;
    background:rgba(255,212,122,.10); border:1px solid rgba(255,212,122,.32); box-shadow:0 1px 0 rgba(255,212,122,.22); letter-spacing:.5px; }
  .tip i { font-style:normal; color:#b9c9da; }

  /* ---- 技能栏：三张符卡（金印大字形 + 键位金角标 + 冷却锥） ---- */
  #skillBar { right:24px; bottom:216px; gap:9px; }
  .sk { position:relative; width:68px; height:74px; border-radius:14px; overflow:hidden; justify-content:center; padding-bottom:6px;
    background:linear-gradient(165deg, rgba(28,39,58,.90) 0%, rgba(12,18,31,.86) 100%); border:1px solid rgba(255,212,122,.32);
    box-shadow:0 10px 24px rgba(0,0,0,.42), inset 0 1px 0 rgba(255,255,255,.08);
    transition:transform .16s, border-color .16s, box-shadow .16s; }
  .sk::before { position:absolute; left:0; right:0; top:7px; text-align:center; font-family:"Noto Serif SC",serif; font-weight:700;
    font-size:36px; line-height:1; color:var(--gold); opacity:.20; pointer-events:none; }
  #sk_dash::before { content:'风'; } #sk_star::before { content:'火'; } #sk_seal::before { content:'符'; }
  .sk b { position:absolute; left:6px; top:6px; z-index:2; width:17px; height:17px; border-radius:6px; display:grid; place-items:center;
    font-size:10.5px; font-weight:700; color:#231604; background:linear-gradient(180deg,#ffe6b0,#ffbf55);
    box-shadow:0 2px 6px rgba(0,0,0,.35); }
  .sk > span:not(.skcd) { position:relative; z-index:2; font-size:11.5px; letter-spacing:1px; color:#f6eedb; text-shadow:0 1px 3px rgba(0,0,0,.75); }
  .sk .skcd { z-index:1; border-radius:13px; }
  .sk:hover { transform:translateY(-3px); border-color:rgba(255,212,122,.70);
    box-shadow:0 14px 30px rgba(0,0,0,.5), 0 0 18px rgba(255,200,110,.18); }
  .sk.cool { border-color:rgba(186,214,255,.14); color:rgba(232,246,255,.45); }
  .sk.cool::before { opacity:.08; }

  /* ---- 角色栏左下：四色珠 + 玉牌高亮 ---- */
  #roleBar { left:18px; bottom:62px; padding:6px 8px; gap:4px; border-radius:14px; display:flex; align-items:center;
    border:1px solid rgba(255,212,122,.16); background:linear-gradient(160deg, rgba(15,23,37,.92), rgba(9,14,24,.82));
    backdrop-filter:blur(12px); box-shadow:0 10px 28px rgba(0,0,0,.36), inset 0 1px 0 rgba(255,255,255,.05); }
  #roleBar .rt { font-family:"Noto Serif SC",serif; font-size:10.5px; letter-spacing:4px; color:#93a6bb; padding:0 8px 0 6px;
    border-right:1px solid rgba(186,214,255,.14); margin-right:4px; }
  #roleBar button { display:inline-flex; align-items:center; gap:6px; padding:6px 12px; border-radius:9px; border:1px solid transparent;
    background:transparent; color:#b9cbe0; font-size:12.5px; letter-spacing:1.5px; cursor:pointer; transition:background .18s, color .18s, box-shadow .18s; }
  #roleBar button::before { content:''; width:7px; height:7px; border-radius:50%; flex:none; background:var(--c,#9fb3c8); }
  #roleBar button:nth-of-type(1) { --c:#8fe3c0; } #roleBar button:nth-of-type(2) { --c:#7fb2ff; }
  #roleBar button:nth-of-type(3) { --c:#ffd47a; } #roleBar button:nth-of-type(4) { --c:#ff9fc4; }
  #roleBar button:hover { background:rgba(255,212,122,.10); color:#fff3d9; }
  #roleBar button.on { background:linear-gradient(180deg, rgba(255,212,122,.28), rgba(255,180,90,.10)); border-color:rgba(255,212,122,.58);
    color:var(--gold-hi); font-weight:600; box-shadow:0 4px 14px rgba(255,180,90,.18); }
  #roleBar button.on::before { box-shadow:0 0 0 2px rgba(255,212,122,.28), 0 0 10px var(--c); }

  /* ---- 对话气泡：金线书签 + 尾部直角 ---- */
  #bubble { right:24px; bottom:17vh; max-width:min(36vw,380px); padding:12px 16px 12px 18px; border-radius:16px 16px 4px 16px;
    font-size:13.5px; line-height:1.8; color:#eef4ff; background:linear-gradient(155deg, rgba(21,30,47,.95), rgba(10,15,26,.90));
    border:1px solid rgba(255,212,122,.30); box-shadow:0 16px 40px rgba(0,0,0,.5), inset 0 1px 0 rgba(255,255,255,.06);
    backdrop-filter:blur(8px); }
  #bubble::before { content:''; position:absolute; left:6px; top:13px; bottom:13px; width:3px; border-radius:3px;
    background:linear-gradient(180deg,#ffe4a8,#ffb45e); }
  #bubble b { color:var(--gold); font-weight:600; }

  /* ---- 场景闪现字幕 ---- */
  #sceneFlash { font-size:34px; letter-spacing:14px; color:#fff3d9; text-shadow:0 2px 20px rgba(0,0,0,.7), 0 0 34px rgba(255,190,90,.42); }
  #sceneFlash small { letter-spacing:6px; color:#d8e2f0; }

  /* ---- 通关面板：金线题头 + 金按钮 ---- */
  #win { background:radial-gradient(circle at 50% 45%, rgba(20,36,62,.62), rgba(3,5,9,.93)); }
  #win .card { position:relative; width:min(440px,86vw); max-width:none; padding:34px 32px 30px; border-radius:20px;
    border:1px solid rgba(255,212,122,.40);
    background:radial-gradient(ellipse at 50% 0%, rgba(44,58,88,.72), rgba(10,15,26,.95) 64%);
    box-shadow:0 30px 80px rgba(0,0,0,.62), inset 0 1px 0 rgba(255,255,255,.08), 0 0 0 6px rgba(255,212,122,.04); }
  #win .card::before { content:''; position:absolute; left:30px; right:30px; top:0; height:1px;
    background:linear-gradient(90deg, transparent, rgba(255,224,160,.9), transparent); }
  #win .card h2 { font-family:"Noto Serif SC",serif; font-size:30px; font-weight:700; letter-spacing:9px; text-indent:9px;
    color:#ffe2a6; text-shadow:0 0 26px rgba(255,190,90,.38); }
  #win .card h2::before { content:'◆ ─────'; display:block; font-size:10px; font-weight:400; letter-spacing:5px; color:rgba(255,212,122,.62);
    margin-bottom:12px; text-shadow:none; }
  #win .card h2::after { content:'───── ◆'; display:block; font-size:10px; font-weight:400; letter-spacing:5px; color:rgba(255,212,122,.62);
    margin-top:12px; text-shadow:none; }
  #win .card p { font-size:13.5px; color:#bccbde; line-height:2; margin:16px 0 24px; letter-spacing:.6px; }
  #win .card button { padding:11px 36px; border-radius:999px; border:none; font-size:14px; font-weight:700; letter-spacing:4px;
    text-indent:4px; color:#231604; background:linear-gradient(180deg,#ffe9b8,#ffc15e); cursor:pointer;
    box-shadow:0 8px 24px rgba(255,170,60,.35), inset 0 1px 0 rgba(255,255,255,.6); transition:transform .15s, box-shadow .15s; }
  #win .card button:hover { transform:translateY(-2px); box-shadow:0 12px 30px rgba(255,170,60,.5), inset 0 1px 0 rgba(255,255,255,.6); }

  /* ---- 载入页 ---- */
  #loading { background:radial-gradient(ellipse at 50% 45%, #0d1524, #05060a 72%); color:var(--gold); font-family:"Noto Serif SC",serif;
    font-size:15px; letter-spacing:9px; text-indent:9px; }

  /* ---- 触屏：摇杆 / 挥击 ---- */
  #stick { left:18px; bottom:18px; width:122px; height:122px; border:1px solid rgba(255,212,122,.24);
    background:radial-gradient(circle, rgba(17,26,41,.52), rgba(8,12,20,.30)); box-shadow:inset 0 0 22px rgba(0,0,0,.38); }
  #knob { left:34px; top:34px; width:54px; height:54px; background:radial-gradient(circle at 35% 30%, rgba(255,228,170,.58), rgba(200,160,90,.26));
    border:1px solid rgba(255,224,170,.68); box-shadow:0 6px 16px rgba(0,0,0,.42); }
  #atkBtn { right:20px; bottom:108px; width:86px; height:86px; font-family:"Noto Serif SC",serif; font-size:15px; letter-spacing:3px;
    text-indent:3px; color:#ffe6c8; border:1.5px solid rgba(255,200,140,.62);
    background:radial-gradient(circle at 35% 30%, rgba(124,62,42,.85), rgba(38,18,16,.90));
    box-shadow:0 10px 26px rgba(0,0,0,.5), inset 0 0 0 4px rgba(255,180,120,.12), inset 0 1px 0 rgba(255,255,255,.15); }

  /* ===== 窄屏/移动端（≤900px）：顶部 HUD 缩成左卡、界门改单行横滑、右下技能/挥击/角色重排、气泡上移 ===== */
  @media (max-width:900px) {
    .hud { left:8px; top:8px; padding:9px 10px 9px 12px; min-width:0; width:178px; max-width:178px; border-radius:13px; }
    .hud::before { display:none; }
    .hud .t { font-size:10px; letter-spacing:3px; }
    .hud .v { font-size:15px; gap:4px; margin-top:0; }
    .hud .v #shardN { font-size:23px; }
    .shardPips { right:10px; top:17px; gap:5px; }
    .shardPips i { width:8px; height:8px; border-radius:1px; }
    .hud .chips { gap:4px; margin-top:7px; padding-top:7px; max-width:100%; }
    .hud .chips span { font-size:9.5px; padding:3px 6px; border-radius:6px; gap:4px; letter-spacing:.2px; }
    .hud .chips span::before { width:4px; height:4px; }
    .hud .chips span#watchChip, .hud .chips span#roleChip { display:none; }
    .hud .chips span#hpChip { flex:0 0 auto; }

    #zoneBar { left:auto; right:8px; top:8px; transform:none; width:calc(100vw - 204px); max-width:none; flex-wrap:nowrap;
      justify-content:flex-start; gap:2px; padding:3px 4px; border-radius:12px; overflow-x:auto; overflow-y:hidden;
      scrollbar-width:none; -webkit-overflow-scrolling:touch;
      -webkit-mask-image:linear-gradient(90deg,#000 0,#000 90%,transparent 100%); mask-image:linear-gradient(90deg,#000 0,#000 90%,transparent 100%); }
    #zoneBar::-webkit-scrollbar { display:none; }
    #zoneBar::before { display:none; }
    #zoneBar button { flex:none; padding:0 12px; min-height:38px; min-width:44px; display:inline-flex; align-items:center; justify-content:center; font-size:11.5px; letter-spacing:1px; border-radius:9px; }

    #roleBar { left:8px; bottom:150px; padding:3px 4px; gap:1px; border-radius:12px; }
    #roleBar .rt { display:none; }
    #roleBar button { padding:0 10px; min-height:38px; min-width:44px; justify-content:center; font-size:11.5px; gap:4px; border-radius:9px; letter-spacing:.5px; }
    #roleBar button::before { width:5px; height:5px; }

    #skillBar { right:14px; bottom:210px; gap:6px; }
    .sk { width:56px; height:60px; border-radius:12px; padding-bottom:5px; }
    .sk::before { font-size:26px; top:9px; }
    .sk b { left:4px; top:4px; width:15px; height:15px; border-radius:5px; font-size:9.5px; }
    .sk > span:not(.skcd) { font-size:10.5px; letter-spacing:.5px; }
    .sk .skcd { border-radius:10px; }

    #bubble { left:10px; right:auto; top:calc(var(--hb, 164px) + 10px); bottom:auto; max-width:min(74vw,320px); font-size:12px; line-height:1.7;
      padding:9px 12px 9px 16px; border-radius:4px 12px 12px 12px; }
    #bubble::before { left:5px; top:10px; bottom:10px; width:2.5px; }

    .tip { display:none; }
    #sceneFlash { font-size:24px; letter-spacing:9px; }
  }
</style>
'''

rep('</head>', CSS + '</head>')

JS = r'''
<script id="ui-v33-js">
/* v3.3 界面：判据碎片金菱形位同步 / 气血条填充同步 / 移动端界门自动滚到当前世界 / 键位条键帽化 */
(function(){
  function boot(){
    var hud = document.querySelector('.hud');
    if (hud && !hud.querySelector('.shardPips')) {
      var pw = document.createElement('div'); pw.className = 'shardPips';
      pw.innerHTML = '<i></i><i></i><i></i>';
      hud.appendChild(pw);
    }
    var pips = hud ? hud.querySelector('.shardPips') : null;
    var vEl = hud ? hud.querySelector('.v') : null;
    if (vEl && !vEl.querySelector('.of')) {
      var tn = vEl.lastChild;
      if (tn && tn.nodeType === 3) { var of = document.createElement('span'); of.className = 'of'; of.textContent = tn.textContent; vEl.replaceChild(of, tn); }
    }
    var sn = document.getElementById('shardN'), hp = document.getElementById('hpChip'), zb = document.getElementById('zoneBar');
    var lastS = -2, lastH = -1, lastZ = null;
    function sync(){
      if (pips && sn) {
        var raw = (sn.textContent || '').replace(/\s/g, '');
        var free = !/[0-9]/.test(raw);
        if (free !== (hud.classList.contains('free'))) hud.classList.toggle('free', free);
        var n = free ? 0 : (parseInt(raw, 10) || 0);
        if (n !== lastS || free) {
          var key = free ? -1 : n;
          if (key !== lastS) { lastS = key; for (var i = 0; i < pips.children.length; i++) pips.children[i].className = (!free && i < n) ? 'on' : ''; }
        }
      }
      if (hp) {
        var m = (hp.textContent || '').match(/(\d+)/); var h = m ? parseInt(m[1], 10) : 100;
        h = Math.max(0, Math.min(100, h));
        if (h !== lastH) { lastH = h; hp.style.setProperty('--hp', h + '%'); }
      }
      if (zb) {
        var on = zb.querySelector('button.on');
        if (on && on !== lastZ) {
          lastZ = on;
          if (zb.scrollWidth > zb.clientWidth + 2) {
            var l = on.offsetLeft - (zb.clientWidth - on.offsetWidth) / 2;
            try { zb.scrollTo({ left: l, behavior: 'smooth' }); } catch (e) { zb.scrollLeft = l; }
          }
        }
      }
    }
    function markHud(){ if (hud) document.documentElement.style.setProperty('--hb', Math.round(hud.getBoundingClientRect().bottom) + 'px'); }
    markHud(); window.addEventListener('resize', markHud);
    setInterval(function(){ sync(); markHud(); }, 250); sync();
    if (zb) zb.addEventListener('click', function(){ setTimeout(function(){ lastZ = null; }, 80); });

    var tip = document.querySelector('.tip');
    if (tip && !tip.querySelector('kbd')) {
      var K = [['WASD','走'],['Shift','跑（双击御风）'],['空格','跳'],['J','连斩×3'],['1','御风'],['2','星火'],['3','定身符'],
               ['R','骑独角兽'],['M','静音'],['Q','挥手'],['E','交谈'],['V','切立绘/3D'],['B','换表情'],['拖动','转视角'],['Tab','切换世界']];
      tip.innerHTML = K.map(function(p){ return '<span class="h"><kbd>' + p[0] + '</kbd><i>' + p[1] + '</i></span>'; }).join('');
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
</script>
'''

rep('</body>', JS + '\n</body>')

out = D + '万象世界_v33.html'
with io.open(out, 'w', encoding='utf-8') as f:
    f.write(s)
print('OK', len(s))