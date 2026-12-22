# -*- coding: utf-8 -*-
# v5.0 交付截图：国度（牛/鹿/兔/鸡）、山川（鹿/羊）、天空（青龙）实机游玩视角（含 HUD）
import asyncio, os
from playwright.async_api import async_playwright
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
W = '/home/user/道/游戏/灵兽重构_v50_20261222/view/'
SHOTS = [
    ('sky', 0.0, 0.0, 0.0, 0.21, 'sky'),
]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1280, 'height': 800})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('file://' + D + '万象世界_v50.html', timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(1200)
        for zone, px, pz, yaw, pitch, tag in SHOTS:
            await pg.evaluate("(z) => { __dao.pstat.dead = true; if (__dao.World.cur() !== z) __dao.World.setZone(z); }", zone)
            await pg.wait_for_timeout(2400)
            await pg.evaluate("""(a) => { var P = __dao.player; P.x = a[0]; P.z = a[1]; __dao.look.yaw = a[2]; __dao.look.pitch = a[3]; }""", [px, pz, yaw, pitch])
            await pg.wait_for_timeout(1800)
            await pg.evaluate("""(a) => { var P = __dao.player; P.x = a[0]; P.z = a[1]; __dao.look.yaw = a[2]; __dao.look.pitch = a[3]; __dao.pstat.dead = true; }""", [px, pz, yaw, pitch])
            if zone == 'sky':
                info = await pg.evaluate("""() => { var L = __dao.Life._live.sky; var e = L.find(x => x && x.k === 'dragon'); var p = e.rig.root.position; var P = __dao.player; P.x = p.x + 2.2; P.z = p.z + 7.0; __dao.look.yaw = Math.atan2(p.x - P.x, p.z - P.z); __dao.look.pitch = 0.55; return [p.x, p.z]; }""")
                print('dragon', info)
                await pg.wait_for_timeout(400)
            await pg.screenshot(path=os.path.join(W, 'deliver_v50_%s.png' % tag))
            print('shot', tag)
        print('errs', len(errs), errs[:2])
        await b.close()
asyncio.run(main())
