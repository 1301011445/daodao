import asyncio
from playwright.async_api import async_playwright
D='/home/user/Doubao/chats/38460479976583170/道副本游戏/'
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        logs=[]; pg.on('console', lambda m: logs.append(m.text[:150]) if m.type=='info' else None)
        await pg.goto('file://'+D+'万象世界_v44.html', timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(1500)
        r = await pg.evaluate("""() => {
          const out = {};
          out.keys = { Story:Object.keys(__dao.Story), Props:Object.keys(__dao.Props), Life:Object.keys(__dao.Life), World:Object.keys(__dao.World) };
          const sc = __dao.hero.parent;
          const cnt = (root)=>{ let n=0,b=0,tri=0; root.traverse(o=>{ if(o.isMesh){ n++; if((o.name||'').indexOf('bake:')===0){ b++; tri += o.geometry.index? o.geometry.index.count/3 : 0; } } }); return {meshes:n, bake:b, bakeTris:tri}; };
          out.mon = __dao.monsters.map(m=>{ const c=cnt(m.rig.root); c.kind=m.kind; return c; });
          return out;
        }""")
        print(r)
        # enter zones and inspect Story/Props/ Life groups
        for z in ['rain','school','country','town']:
            await pg.evaluate("(z)=>__dao.World.setZone(z)", z)
            await pg.wait_for_timeout(1500)
            r2 = await pg.evaluate("""() => {
              const cnt = (root)=>{ let n=0,b=0; root.traverse(o=>{ if(o.isMesh){ n++; if((o.name||'').indexOf('bake:')===0) b++; } }); return {meshes:n, bake:b}; };
              const sc = __dao.hero.parent;
              let all={meshes:0,bake:0}; sc.traverse(o=>{ if(o.isMesh){ all.meshes++; if((o.name||'').indexOf('bake:')===0) all.bake++; } });
              const S={}; try{ const st=__dao.Story; for (const k in st){ if (st[k] && st[k].isObject3D) S[k]=cnt(st[k]); } }catch(e){ S.err=String(e); }
              return { zone:__dao.curZone&&__dao.curZone(), scene:all, S:Object.keys(S).slice(0,6), Smap:S };
            }""")
            print(z, r2.get('zone'), r2['scene'], r2['Smap'])
        await b.close()
asyncio.run(main())
