import asyncio, json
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
          const bb = new T.Box3().setFromObject(ped);
          out.push({root: ped.position.toArray().map(x=>+x.toFixed(2)), bbox: [bb.min.toArray().map(x=>+x.toFixed(2)), bb.max.toArray().map(x=>+x.toFixed(2))], scale: ped.scale.x});
          ped.children.forEach(function(c){
            const b2 = new T.Box3().setFromObject(c);
            let m = 0, n = 0; c.traverse(function(x){ if (x.isMesh){ m++; n += Math.round((x.geometry.index ? x.geometry.index.count : x.geometry.attributes.position.count)/3); } });
            out.push({t: c.type, pos: c.position.toArray().map(x=>+x.toFixed(2)), rot: c.rotation.toArray().slice(0,3).map(x=>+x.toFixed(2)), bb: [b2.min.toArray().map(x=>+x.toFixed(2)), b2.max.toArray().map(x=>+x.toFixed(2))], m, n, kids: c.children.length});
          });
          return out;
        }""")
        for x in r: print(x)
        await b.close()
asyncio.run(main())
