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
        for z in ['rain','school']:
            await pg.evaluate("(z)=>__dao.World.setZone(z)", z); await pg.wait_for_timeout(1300)
            r = await pg.evaluate("""() => {
              const S = __dao.Story, out = {};
              out.npcsType = Object.prototype.toString.call(S.npcs); out.relicsType = Object.prototype.toString.call(S.relics);
              out.npcsKeys = S.npcs ? Object.keys(S.npcs).slice(0,8) : null;
              out.relKeys = S.relics ? Object.keys(S.relics).slice(0,8) : null;
              const np = S.npcs; let sample=null;
              if (np) { for (const k in np){ const v=np[k]; sample = {k:k, t:Object.prototype.toString.call(v), len: v&&v.length, keys: v&&Object.keys(v).slice(0,6)}; break; } }
              out.sample = sample;
              let npcRoots=null;
              if (np) { const arr = Array.isArray(np) ? np : null; }
              // traverse scene: find groups whose parent is scene and not zone? just report count of bake meshes inside objects attached to scene
              return out;
            }""")
            print(z, str(r)[:800])
        await b.close()
asyncio.run(main())
