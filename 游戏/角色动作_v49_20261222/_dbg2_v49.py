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
          const root = __dao.World.info(__dao.World.cur()).root; let ped = null;
          root.children.forEach(function(o){ if (!ped && o.isGroup && o.userData && o.userData.walk) ped = o; });
          const T = window.THREE; const out = [];
          ped.updateMatrixWorld(true);
          ped.traverse(function(c){
            if (!c.isMesh) return;
            c.geometry.computeBoundingBox(); const bb = c.geometry.boundingBox;
            const w = new T.Vector3(); c.getWorldPosition(w);
            if (bb.max.y - bb.min.y > 1.2 || Math.abs(w.x - ped.position.x) > 1 || Math.abs(w.y - ped.position.y) > 2.2 || Math.abs(w.z - ped.position.z) > 1)
              out.push({geo: c.geometry.type, n: c.geometry.attributes.position.count, bb:[bb.min.toArray().map(x=>+x.toFixed(2)), bb.max.toArray().map(x=>+x.toFixed(2))], wp:[+w.x.toFixed(2),+w.y.toFixed(2),+w.z.toFixed(2)], mat: c.material.map ? 'map' : 'plain', par: c.parent && c.parent.type});
          });
          return {n: out.length, ped: ped.position.toArray().map(x=>+x.toFixed(2)), out: out.slice(0,8)};
        }""")
        print(r)
        await b.close()
asyncio.run(main())
