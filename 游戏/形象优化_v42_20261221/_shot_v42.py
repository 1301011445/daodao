# -*- coding: utf-8 -*-
# v4.2 形象优化对比截图：同机位同动作下 v41 vs v42（桌面 1280x800 / 手机 390x844）
import asyncio, os
from playwright.async_api import async_playwright
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏'
W = '/home/user/道/游戏/形象优化_v42_20261221/view'
async def shoot(pg, path, vp):
    await pg.set_viewport_size(vp)
    await pg.goto('file://' + os.path.join(D, path), timeout=180000)
    await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
    await pg.wait_for_timeout(2000)
    await pg.evaluate("() => { __dao.look.yaw = Math.PI; __dao.look.pitch = 0.05; __dao.player.x = 0; __dao.player.z = -8; __dao.player.speed = 0; }")
    await pg.wait_for_timeout(1500)
    return pg
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        for vp, tag in [({'width':1280,'height':800}, 'desktop'), ({'width':390,'height':844}, 'mobile')]:
            await shoot(pg, '万象世界_v41.html', vp)
            await pg.screenshot(path=os.path.join(W, 'cmp_%s_v41.png' % tag))
            await shoot(pg, '万象世界_v42.html', vp)
            await pg.screenshot(path=os.path.join(W, 'cmp_%s_v42.png' % tag))
        print('errs', len(errs), errs[:2])
        await b.close()
asyncio.run(main())
