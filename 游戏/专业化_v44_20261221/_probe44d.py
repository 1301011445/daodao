import asyncio
from playwright.async_api import async_playwright
D='/home/user/Doubao/chats/38460479976583170/道副本游戏/'
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        await pg.goto('file://'+D+'万象世界_v44.html', timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(1500)
        r = await pg.evaluate("""() => __dao.monsters.map(m => { const o={kind:m.kind}; for (const k in m.rig){ const v=m.rig[k]; o[k] = (v && v.isObject3D) ? 'O3D' : (v===null?'null':typeof v); } return o; })""")
        for x in r: print(x)
        await b.close()
asyncio.run(main())
