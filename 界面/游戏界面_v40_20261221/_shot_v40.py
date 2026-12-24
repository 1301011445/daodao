# -*- coding: utf-8 -*-
# v4.0 实机截图：雨隘五怪朝向（玩家装死后站远处，怪物应各朝各的走路/家方向，不正对镜头）+ 3D 主角 W/S/D 转身
import asyncio, os
from playwright.async_api import async_playwright

D = '/home/user/Doubao/chats/38460479976583170/道副本游戏'
W = '/home/user/道/游戏/角色重构_v40_20261221/view'
HELP = r'''
window.__place = function(px, pz, yaw, pitch){
  var P = __dao.player, L = __dao.look, C = __dao.cam;
  P.x = px; P.z = pz; P.speed = 0; P.jy = 0; P.vy = 0; P.ride = false;
  L.yaw = yaw; L.pitch = pitch;
  C.position.set(px - Math.sin(yaw) * 5.4, 2.55 + pitch * 2.6, pz - Math.cos(yaw) * 5.4);
  C.lookAt(px + Math.sin(yaw) * 3.0, 1.25, pz + Math.cos(yaw) * 3.0);
};
'''


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium',
            args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1100, 'height': 700})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.goto('file://' + os.path.join(D, '万象世界_v40.html'), timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(1500)
        await pg.evaluate(HELP)

        # 装死：怪物不索敌，回各自家点位
        await pg.evaluate("() => { __dao.pstat.dead = true; __dao.monsters.forEach(function(m){ m.x = m.hx; m.z = m.hz; m.px = m.x; m.pz = m.z; m.state = 'idle'; }); }")
        await pg.evaluate("() => __place(0.6, -8.6, Math.PI, 0.10)")
        await pg.wait_for_timeout(2500)
        await pg.evaluate("() => __place(0.6, -8.6, Math.PI, 0.10)")
        await pg.wait_for_timeout(900)
        await pg.screenshot(path=os.path.join(W, 'ingame_v40_a.png'))
        y = await pg.evaluate("() => __dao.monsters.map(function(m){ return [m.kind, +m.yaw.toFixed(2), +m.hx.toFixed(1), +m.hz.toFixed(1)]; })")
        print('yaws A', y)

        await pg.evaluate("() => __place(-0.4, -16.0, Math.PI, 0.10)")
        await pg.wait_for_timeout(2500)
        await pg.evaluate("() => __place(-0.4, -16.0, Math.PI, 0.10)")
        await pg.wait_for_timeout(900)
        await pg.screenshot(path=os.path.join(W, 'ingame_v40_b.png'))

        # 3D 主角：W 前进（背对镜头）
        await pg.evaluate("() => { __dao.pstat.dead = false; __dao.pstat.hp = 100; window.__use2D = false; __dao.monsters.forEach(function(m){ m.x = m.hx; m.z = m.hz; m.px = m.x; m.pz = m.z; m.state = 'idle'; m.skillT = 99; m.skCD = 99; m.cd = 99; }); __place(0, -7.0, Math.PI, 0.08); }")
        await pg.wait_for_timeout(500)
        await pg.mouse.move(550, 350)
        await pg.keyboard.down('w')
        await pg.wait_for_timeout(1600)
        await pg.screenshot(path=os.path.join(W, 'ingame_v40_hero_w.png'))
        await pg.keyboard.up('w')
        await pg.wait_for_timeout(400)
        # 3D 主角：S 后退（转身面向镜头）
        await pg.keyboard.down('s')
        await pg.wait_for_timeout(2600)
        await pg.screenshot(path=os.path.join(W, 'ingame_v40_hero_s.png'))
        await pg.keyboard.up('s')
        await pg.wait_for_timeout(300)
        # 3D 主角：D 横移（侧身）
        await pg.keyboard.down('d')
        await pg.wait_for_timeout(2600)
        await pg.screenshot(path=os.path.join(W, 'ingame_v40_hero_d.png'))
        await pg.keyboard.up('d')
        st = await pg.evaluate("() => ({heroYaw: +__dao.anim.heroYaw.toFixed(2), look: +__dao.look.yaw.toFixed(2)})")
        print('hero state', st, 'errs', len(errs), errs[:2])
        await b.close()


asyncio.run(main())