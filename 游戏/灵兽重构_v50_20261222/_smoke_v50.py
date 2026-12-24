import asyncio
from playwright.async_api import async_playwright
D='/home/user/Doubao/chats/38460479976583170/道副本游戏/万象世界_v50.html'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/local/bin/chromium',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg=await b.new_page()
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)[:400])); pg.on('console', lambda m: errs.append('CONSOLE '+m.type+': '+m.text[:300]) if m.type=='error' else None)
        await pg.goto('file://'+D, timeout=180000); await pg.wait_for_timeout(5000)
        print('dao?', await pg.evaluate("() => !!window.__dao"))
        for e in errs[:8]: print('ERR', e)
        await b.close()
asyncio.run(main())
