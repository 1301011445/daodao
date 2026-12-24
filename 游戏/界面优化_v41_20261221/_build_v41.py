# -*- coding: utf-8 -*-
# v4.1 界面优化：读 万象世界_v40.html → 追加 <style id="ui-v41">（墨金玻璃 3.0）→ 写 v41 + 万象世界.html
import io, hashlib, re
S = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
s = io.open(S + '万象世界_v40.html', encoding='utf-8').read()

CSS = r'''
/* ===== v4.1 界面优化：墨金玻璃 3.0 —— HUD 主次两级 / 数字鎏金 / 界门金辉 / 符卡染色 / 键位条瘦身 ===== */

/* ---- HUD：主状态（气血·仙缘·妖·信物）一行 + 环境（步行·雨声·乐·角色）一行；调试 chip 退到右上角小字 ---- */
@media (min-width:901px){
  .hud { max-width:440px; }
  .hud .chips { justify-content:flex-start; }
  .hud .chips span#hpChip    { order:1; }
  .hud .chips span#blessChip { order:2; }
  .hud .chips span#monChip   { order:3; }
  .hud .chips span#relicChip { order:4; }
  .hud .chips span#mountChip { order:5; }
  .hud .chips span#sndChip   { order:6; }
  .hud .chips span#bgmChip   { order:7; }
  .hud .chips span#roleChip  { order:8; }
  .hud .chips span#watchChip { order:9; position:absolute; top:12px; right:14px; font-size:9px !important; letter-spacing:.4px !important;
    padding:2px 6px 2px 5px !important; background:transparent !important; border-color:rgba(120,140,165,.20) !important; color:#70859b !important; opacity:.9; }
  .hud .chips span#watchChip::before { width:4px; height:4px; }
}
.hud { background: radial-gradient(120% 90% at 100% 0%, rgba(255,212,122,.11) 0%, rgba(255,212,122,0) 55%),
  linear-gradient(155deg, rgba(16,25,40,.95) 0%, rgba(9,14,24,.90) 55%, rgba(12,19,31,.93) 100%);
  box-shadow:0 18px 46px rgba(0,0,0,.5), inset 0 1px 0 rgba(255,255,255,.09), inset 0 0 0 1px rgba(255,212,122,.07),
    0 0 0 1px rgba(0,0,0,.35), 0 0 34px -12px rgba(255,190,90,.28); }
.hud .v #shardN { background:linear-gradient(180deg,#fff4d6 0%,#ffd47a 52%,#ffab4f 100%); -webkit-background-clip:text; background-clip:text;
  -webkit-text-fill-color:transparent; color:transparent;
  filter:drop-shadow(0 0 16px rgba(255,180,80,.42)) drop-shadow(0 2px 0 rgba(0,0,0,.35)); }
.hud .shardPips i { box-shadow:0 0 10px rgba(255,190,100,.22); }
.hud .shardPips i.on { box-shadow:0 0 14px rgba(255,200,110,.75), inset 0 1px 0 rgba(255,255,255,.6); }
.hud .chips span { box-shadow:inset 0 1px 0 rgba(255,255,255,.06); }
.hud .chips span#hpChip { box-shadow:inset 0 1px 0 rgba(255,255,255,.18), 0 0 10px -3px rgba(255,120,100,.5); }

/* ---- 界门：选中项鎏金高亮 + 底部金线；未选中更沉 ---- */
#zoneBar { background:linear-gradient(160deg, rgba(16,25,40,.93), rgba(9,14,24,.86));
  box-shadow:0 14px 36px rgba(0,0,0,.42), inset 0 1px 0 rgba(255,255,255,.07), inset 0 0 0 1px rgba(255,212,122,.05); }
#zoneBar button { position:relative; color:#a3b6cb; }
#zoneBar button:hover { background:rgba(255,212,122,.14); color:#fff3d9; }
#zoneBar button.on { background:linear-gradient(180deg, rgba(255,214,130,.44) 0%, rgba(255,168,78,.18) 100%); color:#fff6e2;
  box-shadow:inset 0 0 0 1px rgba(255,224,160,.78), inset 0 1px 0 rgba(255,255,255,.35), 0 6px 18px rgba(255,170,80,.30), 0 0 22px rgba(255,180,90,.20);
  text-shadow:0 0 10px rgba(255,200,120,.45); }
#zoneBar button.on::after { content:''; position:absolute; left:18%; right:18%; bottom:2px; height:2px; border-radius:2px; pointer-events:none;
  background:linear-gradient(90deg, transparent, #ffe1a0, transparent); box-shadow:0 0 8px rgba(255,200,110,.8); }

/* ---- 技能符卡：卡底按符色染色内晕，水印提亮 ---- */
.sk { background:linear-gradient(168deg, rgba(34,48,70,.95) 0%, rgba(13,19,33,.93) 58%, rgba(9,14,25,.97) 100%);
  box-shadow:0 12px 26px rgba(0,0,0,.46), inset 0 1px 0 rgba(255,255,255,.12), inset 0 -16px 22px -14px var(--sk-glow, rgba(255,212,122,.25)),
    inset 0 0 0 1px rgba(255,255,255,.03); }
.sk::before { opacity:.36; text-shadow:0 0 16px var(--sk-glow, rgba(255,212,122,.30)); }
.sk b { box-shadow:0 2px 6px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,255,255,.55); }

/* ---- 底部键位条：瘦身为胶囊，字更沉、键帽更精 ---- */
.tip { font-size:10px; color:#8b9db2; letter-spacing:.3px; gap:2px 8px; padding:6px 16px; border-radius:999px;
  background:linear-gradient(180deg, rgba(12,19,31,.70), rgba(7,11,19,.52)); border-color:rgba(255,212,122,.16); }
.tip kbd { font-size:9px; padding:1px 4.5px; border-radius:4px; }
.tip i { color:#9fb1c5; }

/* ---- 气泡 / 提示胶囊：统一玻璃质感与光晕 ---- */
#bubble { background:linear-gradient(155deg, rgba(22,32,50,.96), rgba(10,15,26,.92));
  box-shadow:0 18px 44px rgba(0,0,0,.52), inset 0 1px 0 rgba(255,255,255,.08), 0 0 0 1px rgba(255,212,122,.07); }
#talkHint, #portalHint { backdrop-filter:blur(8px); padding:7px 18px; font-weight:500; }
#talkHint { background:linear-gradient(180deg, rgba(38,28,14,.86), rgba(20,14,8,.80)); border-color:rgba(255,212,122,.55);
  box-shadow:0 8px 24px rgba(0,0,0,.45), 0 0 22px -8px rgba(255,190,90,.5), inset 0 1px 0 rgba(255,255,255,.10); }
#portalHint { background:linear-gradient(180deg, rgba(12,30,44,.86), rgba(7,18,28,.80)); border-color:rgba(159,232,255,.55);
  box-shadow:0 8px 24px rgba(0,0,0,.45), 0 0 22px -8px rgba(130,220,255,.5), inset 0 1px 0 rgba(255,255,255,.10); }
#roleBar .rt { color:#c9a35e; }

/* ---- 暗角：四周压深一档 + 顶部压暗，画面更聚、UI 更清 ---- */
body::after { background:radial-gradient(ellipse at 50% 46%, rgba(0,0,0,0) 50%, rgba(3,6,12,.56) 100%),
  linear-gradient(180deg, rgba(4,8,15,.36) 0%, rgba(4,8,15,0) 15%); }

@media (max-width:900px){
  .hud { box-shadow:0 12px 30px rgba(0,0,0,.46), inset 0 1px 0 rgba(255,255,255,.08), inset 0 0 0 1px rgba(255,212,122,.08); }
  .hud .chips { gap:4px; }
  #zoneBar button.on::after { display:none; }
}
'''

# 插到 ui-v38 之后
a = s.find('<style id="ui-v38">'); assert a > 0
b = s.find('</style>', a); assert b > 0
b += len('</style>')
assert '<style id="ui-v41">' not in s
s = s[:b] + '\n<style id="ui-v41">' + CSS + '</style>' + s[b:]

old_title = '<title>道 · 万象世界 v4.0（角色重构 v4 · 手办质感九角·朝向只认走路方向 ·'
new_title = '<title>道 · 万象世界 v4.1（界面优化 · 墨金玻璃 3.0 · HUD 主次两级/界门金辉/符卡染色/键位条瘦身 · 角色重构 v4 · 手办质感九角·朝向只认走路方向 ·'
assert s.count(old_title) == 1
s = s.replace(old_title, new_title)

io.open(S + '万象世界_v41.html', 'w', encoding='utf-8').write(s)
io.open(S + '万象世界.html', 'w', encoding='utf-8').write(s)
bts = s.encode('utf-8')
print('v41', len(bts), hashlib.md5(bts).hexdigest(), 'ui-v41', s.count('<style id="ui-v41">'))
