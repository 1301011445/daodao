# -*- coding: utf-8 -*-
import asyncio, json
from playwright.async_api import async_playwright
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
JS = r"""() => {
  const W = __dao.World, cur = W.cur(), root = W.info(cur).root, out = [];
  root.children.forEach(function(o){
    if (!(o.isGroup && o.userData && o.userData.walk)) return;
    const w = o.userData.walk;
    let meshes = 0, tris = 0;
    o.traverse(function(c){ if (c.isMesh){ meshes++; const g = c.geometry; tris += Math.round((g.index ? g.index.count : g.attributes.position.count)/3); } });
    o.updateMatrixWorld(true);
    const bb = new THREE.Box3().setFromObject(o);
    out.push({v: o.userData.ped && o.userData.ped.v, meshes, tris, h:+(bb.max.y-bb.min.y).toFixed(2), lo:+bb.min.y.toFixed(3),
      k: !!(w.knees && w.knees.length===2), e: !!(w.elbows && w.elbows.length===2), b: !!w.body,
      kn: w.knees ? [+(w.knees[0].rotation.x).toFixed(2), +(w.knees[1].rotation.x).toFixed(2)] : null,
      el: w.elbows ? [+(w.elbows[0].rotation.x).toFixed(2), +(w.elbows[1].rotation.x).toFixed(2)] : null,
      bodyY: w.body ? +(w.body.position.y).toFixed(3) : null, bodyRX: w.body ? +(w.body.rotation.x).toFixed(3) : null});
  });
  return out;
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.goto('file://' + D + '万象世界_v49.html', timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(800)
        for z in ('town','school','city'):
            await pg.evaluate("(z)=>{ if(__dao.World.cur()!==z) __dao.World.setZone(z); }", z)
            await pg.wait_for_timeout(1500)
            r = await pg.evaluate(JS)
            print(z, 'n=', len(r), 'sample=', r[0] if r else None)
            print('  meshes', sorted(set(x['meshes'] for x in r)), 'tris', min(x['tris'] for x in r), max(x['tris'] for x in r), 'h', min(x['h'] for x in r), max(x['h'] for x in r), 'lo', sorted(set(x['lo'] for x in r)))
            print('  v49', sorted(set(x['v'] for x in r)), 'knee', all(x['k'] for x in r), 'elbow', all(x['e'] for x in r), 'body', all(x['b'] for x in r))
        print('errs', len(errs), errs[:3])
        await b.close()
asyncio.run(main())
