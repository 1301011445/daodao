# -*- coding: utf-8 -*-
import asyncio
from playwright.async_api import async_playwright
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        await pg.goto('file://' + D + '万象世界_v43.html', timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(1500)
        def q(): return """() => { const g=__dao.hero.parent.children.find(c=>c.geometry&&c.geometry.parameters&&c.geometry.parameters.width===80&&c.geometry.parameters.height===240);
            const bk = g && g.children.filter(c=>c.name && c.name.indexOf('bake:')===0);
            return { groundVis: g?g.visible:null, groundKids: g?g.children.length:0, bakeKids: bk?bk.length:0, bakeVis: bk&&bk[0]?bk[0].visible:null }; }"""
        print('rain   ', await pg.evaluate(q()))
        await pg.evaluate("() => __dao.World.setZone('temple')"); await pg.wait_for_timeout(1500)
        print('temple ', await pg.evaluate(q()))
        await pg.evaluate("() => __dao.World.setZone('rain')"); await pg.wait_for_timeout(2000)
        print('rain←  ', await pg.evaluate(q()))
        await pg.evaluate("() => { const p=__dao.player, lk=__dao.look; p.x=0; p.z=-6; lk.yaw=Math.PI; }")
        await pg.wait_for_timeout(1500)
        await pg.screenshot(path='/home/user/道/游戏/程序优化_v43_20261221/view/v43_rain_back.png')
        print('errs', len(errs), errs[:2])
        await b.close()
asyncio.run(main())
