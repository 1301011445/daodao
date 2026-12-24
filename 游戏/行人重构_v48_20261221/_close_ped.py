# -*- coding: utf-8 -*-
# v4.8 行人特写：冻结行人 → 选 1 名行人 → 按视角摆相机 → 裁剪存 view/<tag>_<zone>_<view>.png
# 用法: _close_ped.py <html文件> <tag> [zones] [pick]   例: _close_ped.py 万象世界_v48.html a town,school,city
import asyncio, os, sys
from playwright.async_api import async_playwright
from PIL import Image
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
W = '/home/user/道/游戏/行人重构_v48_20261221/view/'
FN = sys.argv[1]; TAG = sys.argv[2]
ZONES = sys.argv[3].split(',') if len(sys.argv) > 3 else ['town']
SEL = sys.argv[4] if len(sys.argv) > 4 else 'auto'      # auto | fem | male
VIEWS = [
    ('front34', (0.74, 1.30, 1.98), (0.0, 1.00, 0.0)),
    ('side',    (2.15, 1.16, 0.06), (0.0, 0.98, 0.0)),
    ('back34',  (-0.74, 1.30, -1.98), (0.0, 1.00, 0.0)),
    ('head',    (0.16, 1.62, 0.66), (0.0, 1.585, 0.02)),
    ('headside', (0.56, 1.61, 0.30), (0.0, 1.582, 0.01)),
]
FIND = r"""() => {
  const W = __dao.World, cur = W.cur(), root = W.info(cur).root, out = [];
  root.children.forEach(function(o){
    if (o.isGroup && o.userData && o.userData.walk){
      out.push({ x:o.position.x, y:o.position.y, z:o.position.z, ry:o.rotation.y, fem:!!(o.userData.ped && o.userData.ped.fem), ped:o.userData.ped || null });
    }
  });
  return { cur, peds: out };
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('file://' + D + FN, timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(1200)
        # 隐藏 HUD 只留画布（设定图不出带 HUD 的截图）
        await pg.evaluate("""() => { Array.from(document.body.children).forEach(function(e){ if (!(e.id === 'stage')) e.style.display = 'none';
            else Array.from(e.children).forEach(function(c){ if (c.tagName !== 'CANVAS') c.style.display = 'none'; }); }); }""")
        for zone in ZONES:
            await pg.evaluate("(z) => __dao.World.setZone(z)", zone)
            await pg.wait_for_timeout(1600)
            info = await pg.evaluate(FIND)
            peds = info['peds']
            if not peds: print(zone, 'no peds'); continue
            # 冻结所有行人 + 站姿（停 walkSwing、四肢归零）；主角挪远并隐藏，免得抢镜
            await pg.evaluate("""() => { const root = __dao.World.info(__dao.World.cur()).root;
                root.children.forEach(function(o){ if (!(o.isGroup && o.userData && o.userData.walk)) return;
                    var X = o.position.x, Z = o.position.z, Y = o.position.y;
                    Object.defineProperty(o.position, 'x', { get: function(){ return X; }, set: function(){}, configurable: true });
                    Object.defineProperty(o.position, 'z', { get: function(){ return Z; }, set: function(){}, configurable: true });
                    Object.defineProperty(o.position, 'y', { get: function(){ return Y; }, set: function(){}, configurable: true });
                    var w = o.userData.walk; o.userData.walkPed = w; o.userData.walk = null;
                    w.legs[0].rotation.x = 0; w.legs[1].rotation.x = 0; w.arms[0].rotation.x = 0; w.arms[1].rotation.x = 0; w.head.rotation.y = 0;
                });
                try { __dao.player.x = 0; __dao.player.z = 200; __dao.hero.visible = false; __dao.sprite.visible = false; __dao.shadow.visible = false; } catch(e){}
            }""")
            tgt = None
            if SEL == 'fem': tgt = next((q for q in peds if q['fem']), None)
            elif SEL == 'male': tgt = next((q for q in peds if not q['fem']), None)
            if tgt is None:
                tgt = sorted(peds, key=lambda q: abs(q['z'] + (6 if zone == 'town' else 4)))[0]
            print(zone, 'picked', tgt)
            await pg.evaluate("""() => { var c = __dao.cam; c.position.lerp = function(){}; c.lookAt = function(){}; c.updateProjectionMatrix && 0; }""")
            for nm, off, tg in VIEWS:
                await pg.evaluate("""(a) => { var c = __dao.cam, T = window.THREE, ry = a.ry;
                    var ox = a.ox * Math.cos(ry) + a.oz * Math.sin(ry), oz = -a.ox * Math.sin(ry) + a.oz * Math.cos(ry);
                    var tx = a.tx * Math.cos(ry) + a.tz * Math.sin(ry), tz = -a.tx * Math.sin(ry) + a.tz * Math.cos(ry);
                    var ex = a.px + ox, ey = a.py + a.oy, ez = a.pz + oz;
                    c.position.set(ex, ey, ez);
                    var m = new T.Matrix4().lookAt(new T.Vector3(ex, ey, ez), new T.Vector3(a.px + tx, a.py + a.ty, a.pz + tz), new T.Vector3(0, 1, 0));
                    c.quaternion.setFromRotationMatrix(m); c.updateMatrixWorld(true); }""",
                    {'px': tgt['x'], 'py': tgt['y'], 'pz': tgt['z'], 'ry': tgt['ry'], 'ox': off[0], 'oy': off[1], 'oz': off[2], 'tx': tg[0], 'ty': tg[1], 'tz': tg[2]})
                await pg.wait_for_timeout(500)
                p0 = '/tmp/_ped_full.png'; await pg.screenshot(path=p0)
                im = Image.open(p0).convert('RGB'); w, h = im.size
                if nm.startswith('head'):
                    cw, ch = 560, 560
                    box = ((w - cw) // 2, (h - ch) // 2 - 20, (w + cw) // 2, (h + ch) // 2 - 20)
                else:
                    cw, ch = 560, 720
                    box = ((w - cw) // 2, (h - ch) // 2, (w + cw) // 2, (h + ch) // 2)
                im.crop(box).save(os.path.join(W, '%s_%s_%s.png' % (TAG, zone, nm)))
        print('errs', len(errs), errs[:3])
        await b.close()
asyncio.run(main())