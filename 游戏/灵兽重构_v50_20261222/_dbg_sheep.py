import asyncio
from playwright.async_api import async_playwright
D='/home/user/Doubao/chats/38460479976583170/道副本游戏/万象世界_v50.html'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/local/bin/chromium',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':1280,'height':800})
        await pg.goto('file://'+D, timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length>=5', timeout=120000)
        await pg.evaluate("() => __dao.World.setZone('mountain')"); await pg.wait_for_timeout(2000)
        for i in range(2):
            r=await pg.evaluate("""() => { const f=[]; __dao.hero.parent.traverse(o=>{ if(o.userData&&o.userData.anKind==='sheep'){ const rig=o.userData.anRig; f.push({y:+o.position.y.toFixed(3), legs:o.children.length, rot: o.children.filter(c=>c.isGroup).slice(0,6).map(c=>+c.rotation.x.toFixed(3))}); } }); 
              const lv=__dao.Life._live&&__dao.Life._live.mountain ? __dao.Life._live.mountain.filter(x=>x.k==='sheep').map(x=>({hasRig:!!x.rig, keys:x.rig?Object.keys(x.rig):[], leg0:x.rig&&x.rig.legs&&x.rig.legs[0]?+x.rig.legs[0].rotation.x.toFixed(3):null})) : null; return {f, lv}; }""")
            print(r); await pg.wait_for_timeout(500)
        await b.close()
asyncio.run(main())
