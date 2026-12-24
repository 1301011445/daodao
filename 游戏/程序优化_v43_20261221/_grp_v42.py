# -*- coding: utf-8 -*-
import asyncio, json, sys
from playwright.async_api import async_playwright
F = '/home/user/Doubao/chats/38460479976583170/道副本游戏/' + (sys.argv[1] if len(sys.argv)>1 else '万象世界_v42.html')
JS = r"""() => {
  const scene = __dao.hero.parent; const T = window.THREE;
  const out = [];
  const busy = new Set();
  function mark(o){ if(o) o.traverse && o.traverse(c=>busy.add(c.id)); }
  // 已知动态对象
  try { mark(__dao.hero); mark(__dao.sprite); mark(__dao.mountSprite); mark(__dao.shadow); mark(__dao.gate); } catch(e){}
  (__dao.monsters||[]).forEach(m=>{ mark(m.root||m.mesh||m); });
  (__dao.shards||[]).forEach(s=>mark(s));
  try { (__dao.Life.zombies||[]).forEach(z=>mark(z.root||z.g||z)); } catch(e){}
  try { Object.values(__dao.Props._groups||{}).forEach(mark); } catch(e){}
  try { (__dao.Story.npcs||[]).forEach(mark); (__dao.Story.relics||[]).forEach(mark); } catch(e){}
  try { (__dao.Skills.projs||[]).forEach(mark); } catch(e){}
  for (const c of scene.children){
    if (!c.isGroup && !c.isMesh) continue;
    let n=0, busyN=0, mats=new Set(), geos=new Set(), ops=new Set(), cols=[];
    const box = new T.Box3();
    c.traverse(o=>{ if(o.isMesh){ n++; if(busy.has(o.id)) busyN++; const m=o.material; if(m){ mats.add(m.uuid); if(mats.size<5 && m.color) cols.push(m.color.getHexString()); } if(o.geometry){ geos.add(o.geometry.type); if(o.geometry.index) ops.add('idx'); } } });
    let bb=null; try { box.setFromObject(c); if(isFinite(box.min.x)) bb=[box.min.x.toFixed(1), box.max.x.toFixed(1), box.min.z.toFixed(1), box.max.z.toFixed(1)]; } catch(e){}
    out.push({id:c.id, vis:c.visible, n, busyN, mats:mats.size, geo:[...geos].slice(0,4), cols:cols.slice(0,3), bb});
  }
  out.sort((a,b)=>b.n-a.n);
  return out.slice(0,14);
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        await pg.goto('file://' + F, timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(2000)
        # 在另一场景里也看看（学校：最大的 lazily built 场景）
        r = await pg.evaluate(JS)
        print('RAIN:');
        for x in r: print('  ', json.dumps(x, ensure_ascii=False))
        await pg.evaluate("() => __dao.World.setZone('school')")
        await pg.wait_for_timeout(2500)
        r = await pg.evaluate(JS)
        print('SCHOOL:');
        for x in r: print('  ', json.dumps(x, ensure_ascii=False))
        await b.close()
asyncio.run(main())
