import asyncio
from playwright.async_api import async_playwright
D='/home/user/Doubao/chats/38460479976583170/道副本游戏/'
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        await pg.goto('file://'+D+'万象世界_v44.html', timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(1200)
        r = await pg.evaluate("""() => ({ monKit: typeof MonKit, wmon: typeof window.MonKit, daoKeys: Object.keys(window.__dao).slice(0,60), cur: __dao.curZone(), npczi: __dao.Story.npcs.map(a=>a.zi), relzi: __dao.Story.relics.map(a=>a.zi) })""")
        print(str(r)[:900])
        await pg.evaluate("() => __dao.World.setZone('rain')"); await pg.wait_for_timeout(1500)
        r2 = await pg.evaluate("""() => ({ cur: __dao.curZone(), npczi: __dao.Story.npcs.map(a=>a.zi).slice(0,10), relzi: __dao.Story.relics.map(a=>a.zi).slice(0,10), m0: __dao.monsters[0].state })""")
        print(str(r2)[:600])
        await b.close()
asyncio.run(main())
