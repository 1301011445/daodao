import asyncio
from playwright.async_api import async_playwright
D='/home/user/Doubao/chats/38460479976583170/道副本游戏/'
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        logs=[]; pg.on('console', lambda m: logs.append(m.text[:160]) if m.type=='info' else None)
        await pg.goto('file://'+D+'万象世界_v44.html', timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.evaluate("() => __dao.World.setZone('school')"); await pg.wait_for_timeout(1500)
        r = await pg.evaluate("""() => {
          const out = { npcs: [], relics: [], peop: [] };
          for (const a of __dao.Story.npcs){ if (a.zi !== 8) continue; let n=0,b=0; a.rig.root.traverse(c=>{ if(c.isMesh){ n++; if((c.name||'').indexOf('bake:')===0) b++; } }); out.npcs.push({ name:a.name, n:n, bake:b, head:a.rig.head?true:false, prop:a.rig.prop?true:false }); }
          for (const r of __dao.Story.relics){ if (r.zi !== 8) continue; const root=r.root||r; let n=0,b=0; root.traverse(c=>{ if(c.isMesh){ n++; if((c.name||'').indexOf('bake:')===0) b++; } }); out.relics.push({ name:r.name, n:n, bake:b }); }
          return out;
        }""")
        print(str(r)[:800])
        print('logs contains rigStory:', [l for l in logs if 'rigStory' in l or 'rigStatic' in l][:5])
        await b.close()
asyncio.run(main())
