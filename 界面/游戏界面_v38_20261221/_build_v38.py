# -*- coding: utf-8 -*-
# v3.8 界面精修（墨金玻璃 2.0）：
#   HUD 柔光+仙缘满辉（3/3 鎏金脉冲）/ 界门桌面六列双行对齐 / 技能符卡三色分层（水印在上·名称落底）
#   / 气泡·键位条细节 / 通关面板入场 / 载入页菱形与金线呼吸 / 鎏金玉环摇杆 + 朱金符盘挥击 + 按压反馈 / 减弱动效
#   只加 <style id="ui-v38"> + <script id="ui-v38-js">，不改游戏逻辑；读 v37 写 v38
import io

D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
s = io.open(D + '万象世界_v37.html', encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, ('count', s.count(a), a[:160])
    s = s.replace(a, b)


CSS = r'''<style id="ui-v38">
/* ===== v3.8 界面精修：墨金玻璃 2.0 —— 符卡三色分层 / 界门六列双行 / 鎏金操控盘 / 仙缘满辉 ===== */
:root { --gold:#ffd47a; --gold-hi:#ffe9bd; --gold-deep:#ffb45e; --jade:#8fe3c0; --ink:#0b111c; }

/* ---- HUD：右上柔光 + 金线内缘 + 仙缘满辉 ---- */
.hud { background: radial-gradient(120% 90% at 100% 0%, rgba(255,212,122,.075) 0%, rgba(255,212,122,0) 55%),
  linear-gradient(155deg, rgba(15,23,37,.94) 0%, rgba(9,14,24,.88) 55%, rgba(12,19,31,.91) 100%);
  box-shadow:0 14px 40px rgba(0,0,0,.46), inset 0 1px 0 rgba(255,255,255,.08), inset 0 0 0 1px rgba(255,212,122,.05); }
.hud .chips span { transition: background .25s, border-color .25s, box-shadow .25s, color .25s; }
.hud .chips span#blessChip.full { color:#2c1b02 !important; background:linear-gradient(180deg,#fff1c6,#ffc761) !important;
  border-color:#ffefc9 !important; box-shadow:0 0 14px rgba(255,200,100,.55), inset 0 1px 0 rgba(255,255,255,.55);
  animation:blessPulse 1.6s ease-in-out infinite; }
.hud .chips span#blessChip.full::before { background:#7a4a08; box-shadow:0 0 6px rgba(122,74,8,.6); }
@keyframes blessPulse { 0%,100%{ box-shadow:0 0 10px rgba(255,200,100,.38), inset 0 1px 0 rgba(255,255,255,.55); }
  50%{ box-shadow:0 0 20px rgba(255,205,110,.78), inset 0 1px 0 rgba(255,255,255,.55); } }

/* ---- 界门：≥1000px 六列双行对齐（题签居左竖线，按钮等距） ---- */
@media (min-width:1000px){
  #zoneBar { position:fixed; display:grid; grid-template-columns:repeat(6, auto); grid-auto-flow:row; align-items:center;
    gap:3px 4px; padding:7px 10px 7px 66px; max-width:none; }
  #zoneBar::before { position:absolute; left:0; top:9px; bottom:9px; display:flex; align-items:center; margin:0;
    padding:0 12px 0 14px; border-right:1px solid rgba(255,212,122,.22); }
  #zoneBar button { display:flex; align-items:center; justify-content:center; height:30px; padding:0 8px; white-space:nowrap; text-align:center; }
}

/* ---- 技能符卡：三色主题 + 水印在上、名称落底（不再压字） ---- */
#sk_dash { --sk:#7fe6cf; --sk-glow:rgba(127,230,207,.30); border-color:rgba(127,230,207,.46); }
#sk_star { --sk:#ff9d63; --sk-glow:rgba(255,157,99,.32); border-color:rgba(255,157,99,.50); }
#sk_seal { --sk:#ffe08a; --sk-glow:rgba(255,224,138,.30); border-color:rgba(255,224,138,.50); }
.sk { justify-content:flex-end; padding-bottom:9px;
  background:linear-gradient(168deg, rgba(32,45,66,.94) 0%, rgba(12,18,31,.92) 62%, rgba(10,15,26,.96) 100%);
  box-shadow:0 10px 24px rgba(0,0,0,.42), inset 0 1px 0 rgba(255,255,255,.10), inset 0 -8px 14px rgba(0,0,0,.28);
  transition:transform .16s, border-color .16s, box-shadow .16s, filter .2s; }
.sk::before { top:5px; font-size:30px; opacity:.30; color:var(--sk, var(--gold)); text-shadow:0 0 14px var(--sk-glow, rgba(255,212,122,.25)); }
.sk::after { content:''; position:absolute; left:8px; right:8px; top:0; height:2px; z-index:3; pointer-events:none;
  background:linear-gradient(90deg, transparent, var(--sk, var(--gold)), transparent); opacity:.85; }
.sk b { box-shadow:0 2px 6px rgba(0,0,0,.45), inset 0 0 0 1px rgba(255,255,255,.25); }
.sk > span:not(.skcd) { font-size:11.5px; letter-spacing:2px; text-indent:2px; color:#fff6e6;
  text-shadow:0 1px 3px rgba(0,0,0,.85), 0 0 8px rgba(0,0,0,.55); }
.sk:hover { transform:translateY(-3px); border-color:var(--sk, rgba(255,212,122,.70));
  box-shadow:0 14px 30px rgba(0,0,0,.5), 0 0 20px var(--sk-glow, rgba(255,200,110,.20)), inset 0 1px 0 rgba(255,255,255,.12); }
.sk:active { transform:translateY(-1px) scale(.94); }
.sk.cool { filter:saturate(.35) brightness(.80); }
.sk.cool:hover { transform:none; box-shadow:0 10px 24px rgba(0,0,0,.42); }

/* ---- 气泡 / 键位条：细节收边 ---- */
#bubble { backdrop-filter:blur(10px) saturate(1.1);
  box-shadow:0 16px 40px rgba(0,0,0,.5), inset 0 1px 0 rgba(255,255,255,.08), 0 0 0 1px rgba(255,212,122,.06); }
#bubble b { text-shadow:0 0 12px rgba(255,200,110,.32); }
.tip { border-color:rgba(255,212,122,.20); box-shadow:0 8px 24px rgba(0,0,0,.32), inset 0 1px 0 rgba(255,255,255,.05); }
.tip kbd { background:rgba(255,212,122,.13); border-color:rgba(255,212,122,.38); }

/* ---- 通关面板：入场 ---- */
#win .card { animation:winIn .42s cubic-bezier(.2,.8,.25,1) both; }
@keyframes winIn { from{ opacity:0; transform:translateY(14px) scale(.97); } to{ opacity:1; transform:none; } }

/* ---- 载入页：菱形印 + 金线呼吸 ---- */
#loading { overflow:hidden; }
#loading::before { content:'◆'; position:absolute; left:50%; top:calc(50% - 54px); transform:translateX(-50%); font-size:13px;
  letter-spacing:0; text-indent:0; color:rgba(255,212,122,.78); animation:daoBreath 2.2s ease-in-out infinite; }
#loading::after { content:''; position:absolute; left:50%; top:calc(50% + 28px); width:min(220px,50vw); height:1px; transform:translateX(-50%);
  background:linear-gradient(90deg, transparent, rgba(255,212,122,.8), transparent); animation:daoLine 1.8s ease-in-out infinite; }
@keyframes daoBreath { 0%,100%{ opacity:.45; transform:translateX(-50%) scale(.9); } 50%{ opacity:1; transform:translateX(-50%) scale(1.12); } }
@keyframes daoLine { 0%,100%{ opacity:.35; width:56px; } 50%{ opacity:.95; width:min(220px,50vw); } }

/* ---- 触屏操控：鎏金玉环摇杆 + 朱金符盘挥击，带按压反馈 ---- */
#stick { background:radial-gradient(circle at 50% 50%, rgba(18,30,48,.66) 0%, rgba(10,16,27,.46) 60%, rgba(7,11,19,.66) 100%);
  border:1px solid rgba(255,212,122,.36);
  box-shadow:inset 0 0 24px rgba(0,0,0,.46), inset 0 0 0 6px rgba(255,212,122,.045), 0 10px 26px rgba(0,0,0,.40), 0 0 0 1px rgba(0,0,0,.35); }
#stick::before { content:''; position:absolute; inset:9px; border-radius:50%; border:1px dashed rgba(190,225,255,.22);
  pointer-events:none; animation:skSpin 26s linear infinite; }
#stick::after { content:''; position:absolute; inset:0; border-radius:50%; pointer-events:none;
  background: linear-gradient(90deg, transparent calc(50% - .5px), rgba(255,212,122,.18) 50%, transparent calc(50% + .5px)),
              linear-gradient(0deg, transparent calc(50% - .5px), rgba(255,212,122,.18) 50%, transparent calc(50% + .5px)); }
#knob { background:radial-gradient(circle at 35% 28%, #fff4d2 0%, #ffda92 34%, #cf9a43 78%, #8a5f22 100%);
  border:1px solid rgba(255,238,200,.88);
  box-shadow:0 6px 16px rgba(0,0,0,.5), inset 0 1px 3px rgba(255,255,255,.58), 0 0 16px rgba(255,196,110,.34); }
#atkBtn { color:#fff3da; border:1.5px solid rgba(255,212,122,.72);
  background: radial-gradient(circle at 34% 28%, rgba(255,196,110,.32) 0%, rgba(120,52,34,.88) 40%, rgba(26,13,16,.95) 100%);
  box-shadow:0 12px 30px rgba(0,0,0,.55), inset 0 0 0 4px rgba(255,200,120,.14), inset 0 0 22px rgba(255,140,70,.26), 0 0 24px rgba(255,150,80,.16);
  text-shadow:0 1px 4px rgba(0,0,0,.7), 0 0 10px rgba(255,190,110,.35); transition:transform .12s, box-shadow .16s, filter .16s; }
#atkBtn::before { content:''; position:absolute; inset:7px; border-radius:50%; border:1px dashed rgba(255,224,170,.42);
  pointer-events:none; animation:skSpin 18s linear infinite; }
#atkBtn::after { content:''; position:absolute; inset:-5px; border-radius:50%; border:1px solid rgba(255,212,122,.24); pointer-events:none; }
#atkBtn:active { transform:scale(.93); filter:brightness(1.15);
  box-shadow:0 6px 18px rgba(0,0,0,.5), inset 0 0 0 4px rgba(255,220,160,.26), inset 0 0 28px rgba(255,160,80,.42), 0 0 20px rgba(255,170,90,.32); }
@keyframes skSpin { to { transform:rotate(360deg); } }

/* ---- 窄屏：HUD 更紧凑（细一档字与内距，仍不截字） ---- */
@media (max-width:900px){
  .hud { padding:8px 9px 8px 10px; }
  .hud .t { font-size:9.5px; letter-spacing:3px; }
  .hud .v { font-size:14px; gap:3px; margin-top:0; }
  .hud .v #shardN { font-size:22px; }
  .hud .chips { gap:3px; margin-top:6px; padding-top:6px; }
  .hud .chips span { font-size:9.5px; padding:2.5px 5.5px 2.5px 5px; border-radius:6px; gap:3px; }
  .sk { padding-bottom:6px; }
  .sk::before { top:4px; font-size:24px; }
  .sk::after { left:6px; right:6px; height:1.5px; }
  .sk > span:not(.skcd) { font-size:10.5px; letter-spacing:1px; text-indent:1px; }
}

/* ---- 平板档（600–900px）：符卡/角色栏略微放大，避免大屏上过小 ---- */
@media (min-width:600px) and (max-width:900px){
  #skillBar { gap:8px; }
  .sk { width:64px; height:68px; padding-bottom:7px; }
  .sk::before { top:5px; font-size:28px; }
  .sk > span:not(.skcd) { font-size:11.5px; letter-spacing:1.5px; }
  .sk b { width:16px; height:16px; font-size:10px; }
  #roleBar button { font-size:12.5px; }
}

/* ---- 减弱动效：系统开启 reduce 时全部静态 ---- */
@media (prefers-reduced-motion: reduce){
  #atkBtn::before, #stick::before, #loading::before, #loading::after, .hud .chips span#blessChip.full, #win .card { animation:none !important; }
  .sk, #atkBtn, #zoneBar button, #roleBar button, #bubble, .hud .chips span { transition:none !important; }
}
</style>
'''

JS = r'''<script id="ui-v38-js">
/* v3.8 界面：仙缘满辉同步 / 技能卡语义与键位提示 / 无障碍标记（只读 UI，不改游戏逻辑） */
(function(){
  function boot(){
    document.documentElement.classList.add('ui-v38');
    var atk = document.getElementById('atkBtn');
    if (atk) atk.setAttribute('aria-label', '挥击（攻击）');
    ['sk_dash','sk_star','sk_seal'].forEach(function(id){
      var el = document.getElementById(id); if (!el) return;
      var nm = el.querySelector('span:not(.skcd)');
      var label = nm ? (nm.textContent || '').trim() : '';
      var kb = el.querySelector('b');
      el.setAttribute('role', 'button');
      el.setAttribute('aria-label', label + ' 技能');
      if (kb) el.setAttribute('title', label + '（按键 ' + (kb.textContent || '').trim() + '）');
    });
    var bless = document.getElementById('blessChip');
    if (bless){
      bless.title = '集齐 3 枚仙缘：气血 +20，金辉护体 2.5 秒（挡下一击）';
      var last = null;
      function syncBless(){
        var raw = (bless.textContent || '').replace(/\s/g, '');
        if (raw === last) return; last = raw;
        var m = raw.match(/(\d+)\s*\/\s*(\d+)/);
        var full = !!(m && parseInt(m[1], 10) >= parseInt(m[2], 10));
        bless.classList.toggle('full', full);
        bless.setAttribute('aria-label', '仙缘 ' + (m ? (m[1] + '/' + m[2]) : raw) + (full ? '，已满：下次受击金辉护体' : ''));
      }
      syncBless();
      try { new MutationObserver(syncBless).observe(bless, { childList:true, characterData:true, subtree:true }); } catch(e){}
      setInterval(syncBless, 400);
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
</script>
'''

# 0) 标题
rep('<title>道 · 万象世界 v3.7（全域丧尸交互 v1.7 · 城镇/大厦丧尸接定身符·星火·连斩 · 仙人赐福三枚成「仙缘」 · 丧尸扑抓骤停 · 动作补缺 v1.6 · 物种被动 v1.5 · 动作技能 v1.4 · 12 场景 · 界门互通 · 过街行人 · 水面反射 · NPC 对话 · 多角色）</title>',
    '<title>道 · 万象世界 v3.8（界面精修 v1.8 · 符卡三色分层 · 界门六列双行 · 鎏金摇杆/符盘 · 仙缘满辉 · 全域丧尸交互 v1.7 · 三枚仙缘 · 丧尸扑抓骤停 · 动作补缺 v1.6 · 物种被动 v1.5 · 动作技能 v1.4 · 12 场景 · 界门互通 · 过街行人 · 水面反射 · NPC 对话 · 多角色）</title>')

# 1) 注入 v38 样式与脚本（在 </body> 前）
rep('</body>', CSS + JS + '</body>')

io.open(D + '万象世界_v38.html', 'w', encoding='utf-8').write(s)
io.open(D + '万象世界.html', 'w', encoding='utf-8').write(s)
print('BUILT v38 bytes=%d' % len(s.encode('utf-8')))