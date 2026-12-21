# -*- coding: utf-8 -*-
# v4.8 行人探针：各场景行人数量 / 网格数 / 包围盒 / 身高 / 三角面；以及 DOM 顶层结构（拍设定图隐藏 HUD 用）
import asyncio, sys, json
from playwright.async_api import async_playwright
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
FN = sys.argv[1] if len(sys.argv) > 1 else '万象世界_v47.html'
JS = r"""() => {
  const W = __dao.World, cur = W.cur(), root = W.info(cur).root, out = [];
  root.children.forEach(function(o){
    if (o.isGroup && o.userData && o.userData.walk){
      const bb = new THREE.Box3().setFromObject(o);
      let meshes = 0, tris = 0; o.traverse(c => { if (c.isMesh){ meshes++; const g = c.geometry; tris += Math.round((g.index ? g.index.count : g.attributes.position.count) / 3); } });
      out.push({ x:+o.position.x.toFixed(2), y:+o.position.y.toFixed(2), z:+o.position.z.toFixed(2), ry:+o.rotation.y.toFixed(2),
                 meshes, tris, w:+(bb.max.x-bb.min.x).toFixed(2), h:+(bb.max.y-bb.min.y).toFixed(2), d:+(bb.max.z-bb.min.z).toFixed(2), lo:+bb.min.y.toFixed(3) });
    }
  });
  const dom = Array.from(document.body.children).map(e => e.tagName + '#' + e.id);
  return { cur, n: out.length, peds: out, dom };
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('file://' + D + FN, timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(1200)
        for z in ['town', 'school', 'city']:
            await pg.evaluate("(z) => __dao.World.setZone(z)", z)
            await pg.wait_for_timeout(1500)
            r = await pg.evaluate(JS)
            ps = r['peds']
            print('==', z, 'n=', r['n'], 'meshes(sum)=', sum(p['meshes'] for p in ps), 'tris(sum)=', sum(p['tris'] for p in ps))
            for q in ps[:4]: print('  ', q)
            if z == 'town': print('  dom:', r['dom'][:14])
        print('errs', len(errs), errs[:3])
        await b.close()
asyncio.run(main())