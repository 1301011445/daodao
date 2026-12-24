import asyncio
from playwright.async_api import async_playwright
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        await pg.goto('file://' + D + '万象世界_v49.html', timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.evaluate("() => __dao.World.setZone('town')")
        await pg.wait_for_timeout(1800)
        r = await pg.evaluate("""() => {
          const root = __dao.World.info(__dao.World.cur()).root; const T = window.THREE; const out = [];
          let k = 0;
          root.children.forEach(function(o){
            if (!(o.isGroup && o.userData && o.userData.walk) || k > 2) return; k++;
            // 站姿归零再量
            const w = o.userData.walk;
            w.legs.forEach(g=>g.rotation.x=0); w.arms.forEach(g=>g.rotation.x=0);
            if (w.knees) w.knees.forEach(g=>g.rotation.x=0); if (w.elbows) w.elbows.forEach(g=>g.rotation.x=0);
            if (w.body){ w.body.rotation.set(0,0,0); w.body.position.y=0; }
            w.head.rotation.set(0,0,0);
            o.updateMatrixWorld(true);
            const bb = new T.Box3().setFromObject(o);
            out.push({ped: o.position.toArray().map(x=>+x.toFixed(2)), bb:[bb.min.toArray().map(x=>+x.toFixed(2)), bb.max.toArray().map(x=>+x.toFixed(2))], h:+(bb.max.y-bb.min.y).toFixed(2)});
          });
          return out;
        }""")
        for x in r: print(x)
        await b.close()
asyncio.run(main())
