# -*- coding: utf-8 -*-
import asyncio, os
from playwright.async_api import async_playwright
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏'
SH = os.path.join(D, 'shots')

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium',
            args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1000, 'height': 760})
        await pg.goto('file://' + os.path.join(D, '万象世界_v34.html'), timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=90000)
        await pg.wait_for_timeout(1500)
        # 每怪前摇截图
        spots = [('xiao', 1.2, -10.3), ('san', -1.7, -14.5), ('shi', 0.3, -24.9), ('deng', 1.5, -11.7), ('kite', -1.3, -18.6)]
        for i, (k, px, pz) in enumerate(spots):
            await pg.evaluate('''(a) => {
                var i=a[0], px=a[1], pz=a[2];
                var sc = __dao.monsters[0].root.parent;
                __dao.monsters.forEach(function(x){ if (!x.root.parent) sc.add(x.root); x.dead=false; x.removed=false; x.hp=x.maxHp; x.state='idle'; x.cd=0; x.skCD=0; x.skT=0; x.frozen=0; x.x=x.hx; x.z=x.hz; x.root.visible=true; x.root.position.set(x.hx, x.root.position.y, x.hz); x.root.rotation.x=0; });
                __dao.pstat.hp=__dao.pstat.max; __dao.pstat.inv=0; __dao.pstat.dead=false;
                var m = __dao.monsters[i];
                __dao.player.x = px; __dao.player.z = pz; __dao.look.yaw = Math.PI;
                __t = { step: function(dt,n,t){ for(var j=0;j<n;j++){ t+=dt; __dao.monUpdate(dt,t); } return t; } };
                window.__t2 = __t;
                var t=100; __t2.step(0.05, 1, t);
                // 冻结前摇供截图：把 pre 拉长（只影响截图进程）
                if (m.sk && m.state === 'pre'){ m.sk = Object.assign({}, m.sk, { pre: 90, cd: 90 }); }
            }''', [i, px, pz])
            await pg.wait_for_timeout(700)
            await pg.screenshot(path=os.path.join(SH, '_v34_skill_%s.png' % k))
            print('shot', k)
        # 丧尸倒地截图
        await pg.evaluate('''() => {
            var sc = __dao.monsters[0].root.parent;
            __dao.monsters.forEach(function(x){ x.dead=true; x.t=0; });
            var zs = __dao.Life.zombies(0).filter(function(z){ return z.k === 'zombie'; });
            var z = zs[0];
            __dao.player.x = z.x; __dao.player.z = z.z + 1.6; __dao.look.yaw = Math.PI;
            __dao.strike();
            var t = 500; for (var i=0;i<6;i++){ t+=0.1; __dao.Life.update(0.1,t,0); }
            z.st = 'down'; z.zt = 0.6; __dao.Life.update(0.01, t+0.1, 0);
            window.__zshot = z;
        }''')
        await pg.wait_for_timeout(500)
        await pg.screenshot(path=os.path.join(SH, '_v34_zombie_down.png'))
        print('shot zombie')
        await b.close()

asyncio.run(main())
