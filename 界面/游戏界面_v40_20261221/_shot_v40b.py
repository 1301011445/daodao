# -*- coding: utf-8 -*-
# v4.0.1 2D 立绘朝向截图：按 A 朝左走→停步仍朝左；按 W 背走→停步仍背对；按 D 朝右走→停步仍朝右
import asyncio, os
from playwright.async_api import async_playwright
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏'
W = '/home/user/道/游戏/角色重构_v40_20261221/view'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1100, 'height': 700})
        await pg.goto('file://' + os.path.join(D, '万象世界_v40.html'), timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(1500)
        await pg.evaluate("() => { __dao.look.yaw = Math.PI; __dao.player.x = 0; __dao.player.z = -8; __dao.anim.face = null; }")
        await pg.mouse.move(550, 350)
        for key, name in [('a', 'left'), ('w', 'back'), ('d', 'right')]:
            await pg.keyboard.down(key); await pg.wait_for_timeout(1300); await pg.keyboard.up(key)
            try: await pg.wait_for_function('() => __dao.player.speed < 0.2', timeout=9000)
            except Exception: pass
            await pg.wait_for_timeout(500)
            await pg.screenshot(path=os.path.join(W, 'hero2d_stand_%s.png' % name))
            print(name, await pg.evaluate("() => ({face: __dao.anim.face, sx: +__dao.sprite.scale.x.toFixed(2), spd: +__dao.player.speed.toFixed(2)})"))
        await b.close()
asyncio.run(main())
