# -*- coding: utf-8 -*-
# v4.5 建筑近景检查图（冻结游戏相机后自由机位）
import asyncio, os, sys
from playwright.async_api import async_playwright
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
W = '/home/user/道/游戏/建筑重构_v45_20261221/view'
CLOSE = [
  ('gate',   'rain',    (0, 3.6, -23.5), (0, 6.0, -34)),
  ('gate2',  'rain',    (4.5, 2.2, -28.0), (-1.5, 5.5, -34)),
  ('street', 'town',    (0.5, 2.4, 4.5), (-1.0, 3.4, -14)),
  ('shop',   'town',    (2.4, 1.9, -2.5), (-10.5, 2.6, -8)),
  ('shop2',  'town',    (1.5, 1.8, -16.0), (10.5, 3.0, -20)),
  ('teach',  'school',  (0, 3.4, 3.0),  (0, 7.5, -36)),
  ('door',   'school',  (-4, 2.4, -24.0), (0, 4.5, -36)),
  ('skyline','city',    (0, 3.0, 6.0),  (0, 22.0, -30)),
  ('podium', 'city',    (3.0, 2.4, 2.0), (16, 4.5, -8)),
  ('lane',   'country', (0, 2.6, 4.0),  (0, 2.6, -16)),
  ('house',  'country', (1.5, 2.0, -2.0), (-10, 2.8, -8)),
  ('ancest', 'temple',  (0, 3.4, 3.0),  (0, 6.6, -15)),
  ('eave',   'temple',  (0.0, 4.4, -4.5), (0, 7.2, -15)),
  ('side',   'temple',  (7.5, 3.2, -8.0), (0, 6.0, -15.5)),
]
def LOOK(px, py, pz, tx, ty, tz):
    return ("() => { const c = __dao.cam; if (!c.__free){ c.__free = 1; c.__ps = c.position.set.bind(c.position); c.__lk = c.lookAt.bind(c);"
            " c.position.set = function(){}; c.lookAt = function(){}; }"
            " c.__ps(%f,%f,%f); c.__lk(%f,%f,%f); c.updateMatrixWorld(true); }" % (px, py, pz, tx, ty, tz))
async def main():
    only = sys.argv[1:] or None
    errs = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('file://' + D + '万象世界_v45.html', timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(1200)
        for name, z, cp, lk in CLOSE:
            if only and name not in only: continue
            await pg.evaluate("(z) => __dao.World.setZone(z)", z)
            await pg.wait_for_timeout(1100)
            await pg.evaluate(LOOK(*cp, *lk)); await pg.wait_for_timeout(500)
            await pg.screenshot(path=os.path.join(W, 'close_%s_v45.png' % name))
            print('shot', name)
        print('errs', len(errs), errs[:3])
        await b.close()
asyncio.run(main())