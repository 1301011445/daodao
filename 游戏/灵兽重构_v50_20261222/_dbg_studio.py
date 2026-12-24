import asyncio
from playwright.async_api import async_playwright
D='/home/user/Doubao/chats/38460479976583170/道副本游戏/万象世界_v50.html'
import importlib.util, io
src=io.open('/home/user/道/游戏/灵兽重构_v50_20261222/_studio_v50.py',encoding='utf-8').read()
JS=src.split('JS = r"""')[1].split('"""\nasync def main')[0]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/local/bin/chromium',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':1280,'height':800})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.goto('file://'+D, timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length>=5', timeout=120000)
        await pg.wait_for_timeout(1000)
        await pg.evaluate(JS)
        print('init type', await pg.evaluate("() => typeof window.__studioInit"))
        try:
            print('init res', await pg.evaluate("() => { __studioInit(); return [typeof window.__studio, !!window.__studio]; }"))
        except Exception as e:
            print('init err', str(e)[:300])
        print('after', await pg.evaluate("() => [typeof window.__studio, typeof window.__studioPose, document.body.children.length]"))
        print('errs', errs[:4])
        await b.close()
asyncio.run(main())
