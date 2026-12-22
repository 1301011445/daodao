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
          let ped = null; root.children.forEach(function(o){ if (!ped && o.isGroup && o.userData && o.userData.walk) ped = o; });
          ped.updateMatrixWorld(true);
          const w = ped.userData.walk;
          function tag(n){ if (n === w.body) return 'body'; if (w.legs.indexOf(n)>=0) return 'leg'+w.legs.indexOf(n); if (w.knees && w.knees.indexOf(n)>=0) return 'knee'+w.knees.indexOf(n);
            if (w.arms.indexOf(n)>=0) return 'arm'+w.arms.indexOf(n); if (w.elbows && w.elbows.indexOf(n)>=0) return 'elbow'+w.elbows.indexOf(n); return n===w.head?'head':(n===ped?'root':'?'); }
          const px = ped.position.x, pz = ped.position.z;
          ped.traverse(function(c){
            if (!c.isMesh) return;
            c.geometry.computeBoundingBox();
            const bb = c.geometry.boundingBox.clone().applyMatrix4(c.matrixWorld);
            if (Math.abs(bb.max.x - px) > 1.2 || Math.abs(bb.min.x - px) > 1.2 || Math.abs(bb.max.z - pz) > 1.2 || Math.abs(bb.min.z - pz) > 1.2)
              out.push({name: c.name, par: tag(c.parent), par2: c.parent.parent && tag(c.parent.parent), cnt: c.geometry.attributes.position.count,
                        local:[c.geometry.boundingBox.min.toArray().map(x=>+x.toFixed(2)), c.geometry.boundingBox.max.toArray().map(x=>+x.toFixed(2))],
                        wbb:[bb.min.toArray().map(x=>+x.toFixed(2)), bb.max.toArray().map(x=>+x.toFixed(2))]});
          });
          return out;
        }""")
        for x in r: print(x)
        await b.close()
asyncio.run(main())
