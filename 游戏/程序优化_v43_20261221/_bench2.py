# -*- coding: utf-8 -*-
import asyncio, json
from playwright.async_api import async_playwright
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
async def one(b, fn, zone):
    pg = await b.new_page(viewport={'width':1280,'height':800})
    await pg.goto('file://' + D + fn, timeout=180000)
    await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
    await pg.wait_for_timeout(1500)
    await pg.evaluate("(z) => __dao.World.setZone(z)", zone)
    await pg.wait_for_timeout(3000)
    r = await pg.evaluate("""() => { const i = __dao.renderer.info; const scene=__dao.hero.parent;
      const per={}; scene.children.forEach(c=>{ if(!c.visible) return; let n=0; c.traverse(o=>{ if(o.isMesh) n++; }); if(n>0) per[(c.name||c.type)+'#'+c.id]=n; });
      return { calls:i.render.calls, tris:i.render.triangles, per }; }""")
    await pg.close(); return r
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        for zone in ['school', 'temple']:
            for fn in ['万象世界_v42.html', '万象世界_v43.html']:
                r = await one(b, fn, zone)
                top = sorted(r['per'].items(), key=lambda kv:-kv[1])[:8]
                print(zone, fn[-8:-5], 'calls', r['calls'], 'tris', r['tris'], top)
        await b.close()
asyncio.run(main())
