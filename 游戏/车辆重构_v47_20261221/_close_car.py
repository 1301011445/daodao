# -*- coding: utf-8 -*-
# 车辆特写：冻结相机 → 找车 → 多机位近景，裁剪中心区存 view/close_<tag>_<zone>_<name>.png
import asyncio, os, sys
from playwright.async_api import async_playwright
from PIL import Image
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
FN = sys.argv[1]; TAG = sys.argv[2]
ZONES = sys.argv[3].split(',') if len(sys.argv) > 3 else ['town', 'city']
W = '/home/user/道/游戏/车辆重构_v47_20261221/view/'
FIND = r"""() => {
  var W = __dao.World, cur = W.cur(), root = W.info(cur).root, out = [];
  root.children.forEach(function(o){
    if (o.isGroup && o.children.length >= 6){
      var bb = new THREE.Box3().setFromObject(o);
      out.push({ x:o.position.x, y:o.position.y, z:o.position.z, ry:o.rotation.y, n:o.children.length,
                 sx:+(bb.max.x-bb.min.x).toFixed(2), sy:+(bb.max.y-bb.min.y).toFixed(2), sz:+(bb.max.z-bb.min.z).toFixed(2), lo:+(bb.min.y).toFixed(2) });
    }
  });
  return out;
}"""
VIEWS = [('front34', (3.25, 1.55, 4.35), (0, 0.70, 0.1)), ('side', (6.6, 1.2, 0.1), (0, 0.78, 0)), ('rear34', (-3.25, 1.60, -4.35), (0, 0.70, -0.1)), ('front', (0.0, 1.05, 5.6), (0, 0.72, 0))]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        errs = []; logs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.on('console', lambda m: (logs.append(m.text[:160]) if ('car' in m.text or 'Bake' in m.text or m.type == 'error') else None))
        await pg.goto('file://' + D + FN, timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(1500)
        for zone in ZONES:
            await pg.evaluate("(z) => __dao.World.setZone(z)", zone)
            await pg.wait_for_timeout(1800)
            objs = await pg.evaluate(FIND)
            cars = [o for o in objs if abs(o['y'] - 0.065) < 0.02 and 1.72 < o['sy'] < 1.96 and 9 <= o['n'] <= 12]
            if not cars: print(zone, 'no cars', objs[:6]); continue
            cars.sort(key=lambda o: abs(o['z'] + 22) + abs(o['x'] - 2.5) * 0.1); car = cars[0]
            print(zone, 'picked', car, 'n_cars', len(cars))
            # 冻结本场景全部车（position.x/z 变只读）→ 镜头期间车流不动、不遮挡
            await pg.evaluate("""(a) => {
                var root = __dao.World.info(__dao.World.cur()).root;
                root.children.forEach(function(o){
                  if (!o.isGroup || o.children.length < 9 || o.children.length > 12) return;
                  if (Math.abs(o.position.y - a.y) > 0.005) return;
                  var X = o.position.x, Z = o.position.z;
                  Object.defineProperty(o.position, 'x', { get: function(){ return X; }, set: function(){}, configurable: true });
                  Object.defineProperty(o.position, 'z', { get: function(){ return Z; }, set: function(){}, configurable: true });
                });
            }""", {'y': car['y']})
            await pg.evaluate("""() => { var c = __dao.cam; if (!c.__frozen) { c.__frozen = 1; c.position.set = function(){}; c.lookAt = function(){}; } }""")
            for nm, off, tgt in VIEWS:
                await pg.evaluate("""(a) => { var c = __dao.cam, T = window.THREE;
                    var ex = a.cx + a.ox, ey = a.cy + a.oy, ez = a.cz + a.oz;
                    c.position.x = ex; c.position.y = ey; c.position.z = ez;
                    var m = new T.Matrix4().lookAt(new T.Vector3(ex, ey, ez), new T.Vector3(a.cx + a.tx, a.cy + a.ty, a.cz + a.tz), new T.Vector3(0, 1, 0));
                    c.quaternion.setFromRotationMatrix(m); c.updateMatrixWorld(true); }""",
                    {'cx': car['x'], 'cy': car['y'], 'cz': car['z'], 'ox': off[0], 'oy': off[1], 'oz': off[2], 'tx': tgt[0], 'ty': tgt[1], 'tz': tgt[2]})
                await pg.wait_for_timeout(450)
                p0 = '/tmp/_car_full.png'; await pg.screenshot(path=p0)
                im = Image.open(p0).convert('RGB'); w, h = im.size
                cw, ch = 760, 540
                im.crop(((w - cw)//2, (h - ch)//2 - 20, (w + cw)//2, (h + ch)//2 - 20)).save(os.path.join(W, 'close_%s_%s_%s.png' % (TAG, zone, nm)))
        print('errs', len(errs), errs[:3])
        print('logs', len(logs)); [print('  ', x) for x in logs[:14]]
        await b.close()
asyncio.run(main())
