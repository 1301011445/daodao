# -*- coding: utf-8 -*-
import asyncio, json
from playwright.async_api import async_playwright
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
JS = r"""() => {
  const r = __dao.renderer; const sc = __dao.hero.parent;
  const info = r.info; info.autoReset = false;
  function count(){ info.reset(); r.render(sc, __dao.cam || __dao.camera); return info.render.calls; }
  const base = count(); const out = [];
  const kids = sc.children.filter(c=>c.visible);
  for (const c of kids){
    // 找相机
    let cam = null; sc.traverse(o=>{}); 
    c.visible = false; 
    let n = 0; try { n = __dao.cam ? (info.reset(), r.render(sc, __dao.cam), info.render.calls) : -1; } catch(e){ n = -2; }
    c.visible = true; if (n > 0) out.push([(c.name||c.type)+'#'+c.id, base - n]);
  }
  info.autoReset = true;
  return { base, out: out.sort((a,b)=>b[1]-a[1]).slice(0,10) };
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        for fn in ['万象世界_v42.html', '万象世界_v43.html']:
            pg = await b.new_page(viewport={'width':1280,'height':800})
            await pg.goto('file://' + D + fn, timeout=180000)
            await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
            await pg.wait_for_timeout(1200)
            await pg.evaluate("() => __dao.World.setZone('school')")
            await pg.wait_for_timeout(2500)
            print(fn[-8:-5], await pg.evaluate("() => { try { return Object.keys(__dao).filter(k=>/cam/i.test(k)); } catch(e){ return String(e); } }"))
            r = await pg.evaluate(JS)
            print(' ', fn[-8:-5], json.dumps(r, ensure_ascii=False))
            await pg.close()
        await b.close()
asyncio.run(main())
