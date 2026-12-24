# -*- coding: utf-8 -*-
# v4.5 建筑重构：同机位截 v44/v45（对比）+ 建筑近景检查图 + 收集报错/合批日志
import asyncio, os, sys
from playwright.async_api import async_playwright
from PIL import Image
import numpy as np
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
W = '/home/user/道/游戏/建筑重构_v45_20261221/view'
ZONES = ['rain', 'country', 'town', 'school', 'city', 'temple']
CAM = r"""() => {
  const r = __dao.renderer, cam = __dao.cam, p = __dao.player, lk = __dao.look;
  const fx = Math.sin(lk.yaw), fz = Math.cos(lk.yaw);
  cam.position.set(p.x - fx*5.4, 2.55 + lk.pitch*2.6, p.z - fz*5.4);
  cam.lookAt(p.x + fx*3.0, 1.25, p.z + fz*3.0); cam.updateMatrixWorld(true);
}"""
def LOOK(px, py, pz, tx, ty, tz):
    return "() => { const cam = __dao.cam; cam.position.set(%f,%f,%f); cam.lookAt(%f,%f,%f); cam.updateMatrixWorld(true); }" % (px, py, pz, tx, ty, tz)
CLOSE = [
  ('gate',   'rain',    (0, 4.2, -24.5), (0, 6.2, -34)),
  ('street', 'town',    (0.5, 2.4, 4.5), (-1.0, 3.4, -14)),
  ('shop',   'town',    (2.4, 1.9, -2.5), (-10.5, 2.6, -8)),
  ('teach',  'school',  (0, 3.4, 3.0),  (0, 7.5, -36)),
  ('door',   'school',  (0, 2.6, -20.0), (0, 4.8, -36)),
  ('skyline','city',    (0, 3.0, 6.0),  (0, 22.0, -30)),
  ('podium', 'city',    (3.0, 2.4, 2.0), (16, 4.5, -8)),
  ('lane',   'country', (0, 2.6, 4.0),  (0, 2.6, -16)),
  ('house',  'country', (1.5, 2.0, -2.0), (-10, 2.8, -8)),
  ('ancest', 'temple',  (0, 3.4, 3.0),  (0, 6.6, -15)),
  ('eave',   'temple',  (0.0, 4.4, -4.5), (0, 7.2, -15)),
]
async def main():
    errs = []; logs = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.on('console', lambda m: (logs.append(m.text[:200]) if ('Bake' in m.text or 'Arch' in m.text or m.type == 'error') else None))
        await pg.goto('file://' + D + '万象世界_v45.html', timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(1500)
        for z in ZONES:
            await pg.evaluate("(z) => __dao.World.setZone(z)", z)
            await pg.wait_for_timeout(1500)
            await pg.evaluate(CAM); await pg.wait_for_timeout(400)
            await pg.screenshot(path=os.path.join(W, 'desktop_%s_v45.png' % z))
        print('errs', len(errs), errs[:3])
        print('logs', len(logs)); [print('  ', x) for x in logs[:30]]
        await b.close()
    # 与 v44 同机位做像素差
    if os.path.exists(os.path.join(W, 'desktop_rain_v44.png')):
        for z in ZONES:
            if not os.path.exists(os.path.join(W, 'desktop_%s_v44.png' % z)): continue
            a = np.asarray(Image.open(os.path.join(W, 'desktop_%s_v44.png' % z)).convert('RGB')).astype(np.float32)
            c = np.asarray(Image.open(os.path.join(W, 'desktop_%s_v45.png' % z)).convert('RGB')).astype(np.float32)
            d = np.abs(a - c)
            print('%-8s mean|D|=%.2f  >24 %.2f%%' % (z, float(d.mean()), float((d.max(axis=2) > 24).mean() * 100)))
asyncio.run(main())