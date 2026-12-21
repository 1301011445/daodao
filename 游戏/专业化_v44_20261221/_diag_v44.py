import asyncio, sys
from playwright.async_api import async_playwright
D='/home/user/Doubao/chats/38460479976583170/道副本游戏/'
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1440,'height':810})
        msgs=[]; errs=[]
        pg.on('console', lambda m: msgs.append((m.type, m.text)))
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://'+D+'万象世界_v44.html')
        await pg.wait_for_timeout(6000)
        n = {'rigMonster':0,'rigLife':0,'rigStory':0,'rigStatic':0,'warn':[]}
        for t,x in msgs:
            if t=='warning' or t=='error':
                if '[Bake.rig' in x or 'Bake' in x: n['warn'].append(x[:200])
            if '[Bake.rigMonster]' in x: n['rigMonster']+=1
            if '[Bake.rigLife]' in x: n['rigLife']+=1
            if '[Bake.rigStory]' in x: n['rigStory']+=1
            if '[Bake.rigStatic]' in x: n['rigStatic']+=1
        print('counts', {k:(v if not isinstance(v,list) else len(v)) for k,v in n.items()})
        print('warns:', n['warn'][:8])
        print('errs', errs[:5])
        for t,x in msgs:
            if '[Bake.rigMonster]' in x or '[Bake.rigStory]' in x or '[Bake.rigStatic]' in x: print('  ', x[:160])
        # Perf API
        r = await pg.evaluate("() => { try { var r = window.__dao.Perf.report(); return {ok: !!r, fps: r&&r.fps, calls: r&&r.calls, tris: r&&r.tris, win: r&&r.window, on0: window.__dao.Perf.on(), built: Object.keys(window.__dao.Perf)}; } catch(e){ return {err: String(e)}; } }")
        print('report', r)
        await pg.keyboard.press('p')
        await pg.wait_for_timeout(1500)
        r2 = await pg.evaluate("() => { var el = document.getElementById('perfPanel'); return {on: window.__dao.Perf.on(), cls: el&&el.className, disp: el&&getComputedStyle(el).display, txt: el&&el.querySelector('.pp-num')&&el.querySelector('.pp-num').innerText.slice(0,200)}; }")
        print('after P', r2)
        await pg.screenshot(path='/home/user/道/游戏/专业化_v44_20261221/view/v44_perfPanel_desktop.png')
        await pg.keyboard.press('p'); await pg.wait_for_timeout(400)
        print('after P again on=', await pg.evaluate("() => window.__dao.Perf.on()"))
        # mobile panel
        pg2 = await b.new_page(viewport={'width':390,'height':844})
        await pg.close()
        await pg2.goto('file://'+D+'万象世界_v44.html', wait_until='domcontentloaded', timeout=60000); await pg2.wait_for_timeout(9000)
        await pg2.keyboard.press('p'); await pg2.wait_for_timeout(1200)
        r3 = await pg2.evaluate("() => { var el = document.getElementById('perfPanel'); var b = el.getBoundingClientRect(); return {x:b.x,y:b.y,w:b.width,h:b.height,vw:innerWidth,vh:innerHeight}; }")
        print('mobile panel rect', r3)
        await pg2.screenshot(path='/home/user/道/游戏/专业化_v44_20261221/view/v44_perfPanel_mobile.png')
        await b.close()
asyncio.run(main())
