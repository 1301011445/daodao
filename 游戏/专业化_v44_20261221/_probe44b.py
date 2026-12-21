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
        for z in ['rain','school','country']:
            await pg.evaluate("(z)=>__dao.World.setZone(z)", z); await pg.wait_for_timeout(1300)
            r = await pg.evaluate("""() => {
              const cnt = (root)=>{ let n=0,b=0; root.traverse(o=>{ if(o.isMesh){ n++; if((o.name||'').indexOf('bake:')===0) b++; } }); return [n,b]; };
              const o = {};
              try { const np = __dao.Story.npcs; o.npcs = Object.keys(np).map(k=>[k].concat(cnt(np[k]))); } catch(e){ o.npcsErr=String(e); }
              try { const rl = __dao.Story.relics; o.relics = Object.keys(rl).map(k=>[k].concat(cnt(rl[k]))); } catch(e){ o.relErr=String(e); }
              try { const pg_ = __dao.Props._groups; o.props = Object.keys(pg_).map(k=>[k].concat(cnt(pg_[k]))); } catch(e){ o.propsErr=String(e); }
              try { const li = __dao.Life.list(__dao.curZone()); o.lifeN = li && li.length; o.life0 = li && li[0] ? Object.keys(li[0]) : null; o.life0cnt = li && li[0] && li[0].rig ? cnt(li[0].rig.root) : null; } catch(e){ o.lifeErr=String(e); }
              return o;
            }""")
            print(z, str(r)[:900])
        await b.close()
asyncio.run(main())
