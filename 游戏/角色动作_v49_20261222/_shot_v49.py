# -*- coding: utf-8 -*-
# v4.9 动作对照截图：冻结城镇行人 → 选 1 女 1 男 → 按指定步态相位摆姿 → 侧视/前 3/4 裁特写
# 用法: _shot_v49.py <html文件> <tag>   （tag=before 用 v48 的四肢摆法；tag=after 调 v49 的 __pedWalk）
import asyncio, os, sys, math
from playwright.async_api import async_playwright
from PIL import Image
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
W = '/home/user/道/游戏/角色动作_v49_20261222/view/'
FN = sys.argv[1]; TAG = sys.argv[2]
PHASES = [('p0', 0.55 * math.pi), ('p1', 1.05 * math.pi), ('p2', 1.55 * math.pi), ('p3', 2.05 * math.pi)]
VIEWS = [('side', (2.15, 1.16, 0.06), (0.0, 0.98, 0.0)), ('front34', (0.74, 1.30, 1.98), (0.0, 1.00, 0.0))]

FREEZE = r"""() => {
  const root = __dao.World.info(__dao.World.cur()).root;
  root.children.forEach(function(o){
    if (!(o.isGroup && o.userData && o.userData.walk)) return;
    var X = o.position.x, Z = o.position.z, Y = o.position.y;
    Object.defineProperty(o.position, 'x', { get: function(){ return X; }, set: function(){}, configurable: true });
    Object.defineProperty(o.position, 'z', { get: function(){ return Z; }, set: function(){}, configurable: true });
    Object.defineProperty(o.position, 'y', { get: function(){ return Y; }, set: function(){}, configurable: true });
    o.userData.walkKeep = o.userData.walk; o.userData.walk = null;
  });
  try { __dao.player.x = 0; __dao.player.z = 200; __dao.hero.visible = false; __dao.sprite.visible = false; __dao.shadow.visible = false; } catch(e){}
}"""

POSE = r"""(a) => {
  const p = window.__pedList[a.idx]; p.userData.walk = p.userData.walkKeep;
  const w = p.userData.walk, phase = a.phase, amp = 0.55;
  // 清掉其它关节残留
  if (w.knees){ w.knees[0].rotation.x = 0; w.knees[1].rotation.x = 0; }
  if (w.elbows){ w.elbows[0].rotation.x = 0; w.elbows[1].rotation.x = 0; }
  w.legs[0].rotation.x = 0; w.legs[1].rotation.x = 0; w.arms[0].rotation.x = 0; w.arms[1].rotation.x = 0;
  w.head.rotation.set(0,0,0);
  if (w.body){ w.body.rotation.set(0,0,0); w.body.position.y = 0; }
  if (window.__pedWalk){ window.__pedWalk(p, phase, amp); }
  else {
    var s = Math.sin(phase), x = s * amp;
    w.legs[0].rotation.x = x; w.legs[1].rotation.x = -x;
    w.arms[0].rotation.x = -x * 0.82; w.arms[1].rotation.x = x * 0.82;
    w.head.rotation.y = Math.sin(phase * 0.5) * 0.07;
  }
  p.updateMatrixWorld(true);
}"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('file://' + D + FN, timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(1000)
        await pg.evaluate("""() => { Array.from(document.body.children).forEach(function(e){ if (!(e.id === 'stage')) e.style.display = 'none';
            else Array.from(e.children).forEach(function(c){ if (c.tagName !== 'CANVAS') c.style.display = 'none'; }); }); }""")
        await pg.evaluate("() => __dao.World.setZone('town')")
        await pg.wait_for_timeout(1800)
        await pg.evaluate(FREEZE)
        picks = await pg.evaluate("""() => {
          const root = __dao.World.info(__dao.World.cur()).root; const out = { fem: null, male: null };
          root.children.forEach(function(o){
            if (!(o.isGroup && o.userData && o.userData.walkKeep)) return;
            const fem = !!(o.userData.ped && o.userData.ped.fem);
            const info = { x:o.position.x, y:o.position.y, z:o.position.z, ry:o.rotation.y, fem: fem };
            if (fem && !out.fem) out.fem = info; if (!fem && !out.male) out.male = info;
          });
          // 用索引换传不回去的引用，改传索引
          const all = []; root.children.forEach(function(o){ if (o.isGroup && o.userData && o.userData.walkKeep) all.push(o); });
          window.__pedList = all;
          out.idxFem = all.findIndex(function(o){ return o.userData.ped && o.userData.ped.fem; });
          out.idxMale = all.findIndex(function(o){ return !(o.userData.ped && o.userData.ped.fem); });
          return out;
        }""")
        print('picks', picks.get('fem'), picks.get('male'), picks['idxFem'], picks['idxMale'])
        await pg.evaluate("""() => { var c = __dao.cam; c.position.lerp = function(){}; c.lookAt = function(){}; }""")
        for who, idx in (('fem', picks['idxFem']), ('male', picks['idxMale'])):
            if idx < 0: continue
            tgt = picks[who]
            for pn, ph in PHASES:
                await pg.evaluate("(a) => { " + POSE + " }", {'idx': idx, 'phase': ph})
                for nm, off, tg in VIEWS:
                    await pg.evaluate("""(a) => { var c = __dao.cam, T = window.THREE, ry = a.ry;
                        var ox = a.ox * Math.cos(ry) + a.oz * Math.sin(ry), oz = -a.ox * Math.sin(ry) + a.oz * Math.cos(ry);
                        var tx = a.tx * Math.cos(ry) + a.tz * Math.sin(ry), tz = -a.tx * Math.sin(ry) + a.tz * Math.cos(ry);
                        var ex = a.px + ox, ey = a.py + a.oy, ez = a.pz + oz;
                        c.position.set(ex, ey, ez);
                        var m = new T.Matrix4().lookAt(new T.Vector3(ex, ey, ez), new T.Vector3(a.px + tx, a.py + a.ty, a.pz + tz), new T.Vector3(0, 1, 0));
                        c.quaternion.setFromRotationMatrix(m); c.updateMatrixWorld(true); }""",
                        {'px': tgt['x'], 'py': tgt['y'], 'pz': tgt['z'], 'ry': tgt['ry'], 'ox': off[0], 'oy': off[1], 'oz': off[2], 'tx': tg[0], 'ty': tg[1], 'tz': tg[2]})
                    await pg.wait_for_timeout(220)
                    p0 = '/tmp/_shot49.png'; await pg.screenshot(path=p0)
                    im = Image.open(p0).convert('RGB'); w, h = im.size
                    cw, ch = 560, 720
                    im.crop(((w - cw)//2, (h - ch)//2, (w + cw)//2, (h + ch)//2)).save(os.path.join(W, '%s_%s_%s_%s.png' % (TAG, who, nm, pn)))
        print('errs', len(errs), errs[:2])
        await b.close()
asyncio.run(main())