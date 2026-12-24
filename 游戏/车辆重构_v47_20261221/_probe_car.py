# -*- coding: utf-8 -*-
# 车辆近景探针：冻结相机 → 找到 zone.root 下的车组 → 3/4 前、侧、后 3 个机位截图
import asyncio, os, sys
from playwright.async_api import async_playwright
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
FN = sys.argv[1] if len(sys.argv) > 1 else '万象世界_v46.html'
TAG = sys.argv[2] if len(sys.argv) > 2 else 'old'
W = '/home/user/道/游戏/车辆重构_v47_20261221/view/'

FIND = r"""() => {
  var W = __dao.World, cur = W.cur(), root = W.info(cur).root;
  var out = [];
  root.children.forEach(function(o){
    if (o.isGroup && o.children.length >= 6){
      var bb = new THREE.Box3().setFromObject(o);
      out.push({ id:o.id, x:o.position.x, y:o.position.y, z:o.position.z, ry:o.rotation.y, n:o.children.length,
                 sx:+(bb.max.x-bb.min.x).toFixed(2), sy:+(bb.max.y-bb.min.y).toFixed(2), sz:+(bb.max.z-bb.min.z).toFixed(2), lo:+(bb.min.y).toFixed(2) });
    }
  });
  return { cur: cur, zones: W.list().map(function(z){return z.key;}), objs: out };
}"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('file://' + D + FN, timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(1500)
        for zone in ['town', 'city']:
            await pg.evaluate("(z) => __dao.World.setZone(z)", zone)
            await pg.wait_for_timeout(1600)
            info = await pg.evaluate(FIND)
            print(zone, 'objs', len(info['objs']))
            for o in info['objs'][:14]: print('   ', o)
            if not info['objs']: continue
            # 选车队里第二辆、y≈0.06/0.07 的
            cars = [o for o in info['objs'] if abs(o['y'] - 0.065) < 0.02]
            if not cars: cars = info['objs']
            car = cars[min(1, len(cars) - 1)]
            print('  pick', car)
            # 冻结相机（把 position.set / lookAt 变成空函数，手动写 position + quaternion）
            await pg.evaluate("""() => { var c = __dao.cam; if (!c.__frozen) { c.__frozen = 1; c.position.set = function(){}; c.lookAt = function(){}; } }""")
            for nm, off, tgt in [('front34', (3.6, 1.9, 4.6), (0, 0.75, 0)), ('side', (6.2, 1.5, 0.2), (0, 0.78, 0)), ('rear34', (-3.4, 1.8, -4.4), (0, 0.75, 0))]:
                await pg.evaluate("""(a) => { var c = __dao.cam, T = window.THREE;
                    var ex = a.cx + a.ox, ey = a.cy + a.oy, ez = a.cz + a.oz;
                    c.position.x = ex; c.position.y = ey; c.position.z = ez;
                    var m = new T.Matrix4().lookAt(new T.Vector3(ex, ey, ez), new T.Vector3(a.cx + a.tx, a.cy + a.ty, a.cz + a.tz), new T.Vector3(0, 1, 0));
                    c.quaternion.setFromRotationMatrix(m); c.updateMatrixWorld(true); }""",
                    {'cx': car['x'], 'cy': car['y'], 'cz': car['z'], 'ox': off[0], 'oy': off[1], 'oz': off[2], 'tx': tgt[0], 'ty': tgt[1], 'tz': tgt[2]})
                await pg.wait_for_timeout(500)
                await pg.screenshot(path=os.path.join(W, 'car_%s_%s_%s.png' % (TAG, zone, nm)))
        print('errs', len(errs), errs[:3])
        await b.close()
asyncio.run(main())
