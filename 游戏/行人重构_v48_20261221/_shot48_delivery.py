# -*- coding: utf-8 -*-
# v4.8 交付截图：城镇/学校/城市 正常游玩视角（含 HUD），主角站在行人行进路线前方自然后摄
import asyncio, os, math
from playwright.async_api import async_playwright
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
W = '/home/user/道/游戏/行人重构_v48_20261221/view/'
JS = r"""(zone) => {
  const root = __dao.World.info(__dao.World.cur()).root, out = [];
  root.children.forEach(function(o){ if (o.isGroup && o.userData && o.userData.walk) out.push({x:o.position.x, z:o.position.z, ry:o.rotation.y, fem: !!(o.userData.ped && o.userData.ped.fem)}); });
  return out;
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('file://' + D + '万象世界_v48.html', timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(1000)
        for zone in ('town', 'school', 'city'):
            await pg.evaluate("(z) => { if (__dao.World.cur() !== z) __dao.World.setZone(z); }", zone)
            await pg.wait_for_timeout(2400)
            peds = await pg.evaluate(JS, zone)
            # 选离原点最近的一名行人，把主角放到他/她行进方向的前方 4.2m，镜头朝其背影/侧影
            ped = sorted(peds, key=lambda q: abs(q['x']) + abs(q['z']) + 20 * (0 if q['fem'] else 1))[0]
            fx, fz = math.sin(ped['ry']), math.cos(ped['ry'])
            px, pz = ped['x'] + fx * 4.4, ped['z'] + fz * 4.4
            yaw = math.atan2(-fx, -fz)          # 主角面向行人来向（镜头在主角背后，迎着行人）
            await pg.evaluate("""(a) => { var P = __dao.player; P.x = a[0]; P.z = a[1]; __dao.look.yaw = a[2]; __dao.look.pitch = 0.03; }""", [px, pz, yaw])
            await pg.wait_for_timeout(1600)
            for k in range(3):
                await pg.wait_for_timeout(1000)
                await pg.screenshot(path=os.path.join(W, 'deliver_v48_%s_%d.png' % (zone, k)))
            print(zone, 'ped', {k: round(v, 2) if isinstance(v, float) else v for k, v in ped.items()}, '-> player', round(px, 2), round(pz, 2))
        print('errs', len(errs), errs[:2])
        await b.close()
asyncio.run(main())