# -*- coding: utf-8 -*-
# v4.7 交付截图：城镇/城市正常游玩视角（含 HUD），等车流自然铺开后截
import asyncio, os
from playwright.async_api import async_playwright
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
W = '/home/user/道/游戏/车辆重构_v47_20261221/view/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('file://' + D + '万象世界_v47.html', timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(1000)
        for zone, wait, pos, yaw in (('town', 2200, (4.2, -8, -1.57), -1.57), ('city', 2400, (4.6, -4, -1.57), -1.57)):
            await pg.evaluate("(z) => { if (__dao.World.cur() !== z) __dao.World.setZone(z); }", zone)
            await pg.wait_for_timeout(wait)
            await pg.evaluate("""(a) => { var P = __dao.player; P.x = a[0]; P.z = a[1]; __dao.look.yaw = a[3]; __dao.look.pitch = 0.04; }""", [pos[0], pos[1], 0, yaw])
            await pg.wait_for_timeout(1500)
            for k in range(4):
                await pg.wait_for_timeout(1100)
                await pg.screenshot(path=os.path.join(W, 'deliver_v47_%s_%d.png' % (zone, k)))
            print(zone, await pg.evaluate("() => ({z: __dao.player.z, x: __dao.player.x, cur: __dao.World.cur()})"))
        print('errs', len(errs), errs[:2])
        await b.close()
asyncio.run(main())
