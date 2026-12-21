import asyncio
from playwright.async_api import async_playwright
D='/home/user/Doubao/chats/38460479976583170/道副本游戏/'
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        logs=[]; warns=[]; errs=[]
        pg.on('console', lambda m: (logs.append(m.text[:120]) if m.type=='info' else (warns.append(m.text[:160]) if m.type in ('warning','error') else None)))
        pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        await pg.goto('file://'+D+'万象世界_v44.html', timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        for z in ['school','town','city']:
            await pg.evaluate("(z)=>__dao.World.setZone(z)", z); await pg.wait_for_timeout(1500)
            r = await pg.evaluate("""() => { const sc=__dao.hero.parent, out=[]; sc.traverse(o=>{ if(o.userData && o.userData.walk && out.length<8){ let n=0,bk=0; o.traverse(c=>{ if(c.isMesh){ n++; if((c.name||'').indexOf('bake:')===0) bk++; } }); out.push([n,bk]); } }); return out; }""")
            print(z, 'walk rigs', r)
        print('rigWalk logs', len([l for l in logs if 'rigWalk' in l]), [l for l in logs if 'rigWalk' in l][:3])
        print('rig warns', [w for w in warns if 'Bake' in w][:5], 'errs', errs[:2], 'warns total', len(warns))
        await b.close()
asyncio.run(main())
