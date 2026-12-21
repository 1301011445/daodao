# -*- coding: utf-8 -*-
import asyncio, json, sys
from playwright.async_api import async_playwright
F = '/home/user/Doubao/chats/38460479976583170/道副本游戏/' + (sys.argv[1] if len(sys.argv)>1 else '万象世界_v42.html')
JS = r"""() => {
  const scene = __dao.hero.parent;
  function cnt(o){ let n=0; if(!o) return 0; o.traverse(c=>{ if(c.isMesh||c.isPoints||c.isSprite) n++; }); return n; }
  const top = {}; scene.children.forEach((c,i)=>{ top[(c.name||'')+'|'+c.type+'#'+c.id] = cnt(c); });
  const zl = __dao.World.list(); const zinfo = [];
  for (let i=0;i<zl.length;i++){ const inf = __dao.World.info(i); zinfo.push({i, key:inf.key, name:inf.name, rootId: inf.root ? inf.root.id : null, n: inf.root?cnt(inf.root):0, vis: inf.root?inf.root.visible:null}); }
  const extra = {};
  try { extra.Life = { vis: __dao.Life._vis && __dao.Life._vis(), keys: Object.keys(__dao.Life) }; } catch(e){}
  try { extra.Amb = Object.keys(__dao.Amb); } catch(e){}
  const mods = ['MonKit','Story','Props','Portal','Amb','Skills','Life'];
  const out2 = {};
  for (const m of mods){ try { out2[m] = Object.keys(__dao[m]||{}); } catch(e){} }
  // 顶层可见且非 zone root 的 group 的子节点概览
  const zroots = new Set(zinfo.map(z=>z.rootId));
  const topOther = scene.children.filter(c=>!zroots.has(c.id)).map(c=>({id:c.id, n:cnt(c), vis:c.visible, kids:c.children.length, sample:c.children.slice(0,4).map(k=>(k.name||k.type)+'#'+k.id)}));
  return {top, zinfo, out2, topOther, dps: [__dao.anim, __dao.Life && 1]};
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        await pg.goto('file://' + F, timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(2000)
        r = await pg.evaluate(JS)
        print('ZONES:'); 
        for z in r['zinfo']: print('  ', z)
        print('MODS:'); 
        for k,v in r['out2'].items(): print('  ', k, v[:16])
        print('TOP OTHER (non-zone-root):')
        for c in r['topOther']: print('  ', c)
        print('TOP:'); print('  ', r['top'])
        await b.close()
asyncio.run(main())
