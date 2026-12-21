# -*- coding: utf-8 -*-
import asyncio, json, sys, collections
from playwright.async_api import async_playwright
F = '/home/user/Doubao/chats/38460479976583170/道副本游戏/' + (sys.argv[1] if len(sys.argv)>1 else '万象世界_v42.html')
JS = r"""() => {
  const scene = __dao.hero.parent;
  const out = {types:{}, geoTypes:{}, byRoot:{}, matTypes:{}, multiMat:0, totalGeos:0, meshes:0, visMeshes:0, sprites:0, lights:0, groups:0, points:0};
  const roots = {};
  function rootName(o){ let p=o, depth=0; while(p.parent && p.parent!==scene && depth<3){ p=p.parent; depth++; } return (p.name||p.type)+'#'+p.id; }
  scene.traverse(o=>{
    if(o.isMesh || o.isInstancedMesh || o.isSprite || o.isPoints || o.isLine){
      out.types[o.type]=(out.types[o.type]||0)+1;
      const rk = rootName(o); out.byRoot[rk]=out.byRoot[rk]||{n:0,vis:0}; out.byRoot[rk].n++; if(o.visible) out.byRoot[rk].vis++;
      if(o.isMesh){ out.meshes++; if(o.visible) out.visMeshes++;
        const g=o.geometry; const gt=(g.type||'?'); out.geoTypes[gt]=(out.geoTypes[gt]||0)+1;
        const m=o.material; if(Array.isArray(m)) out.multiMat++; else out.matTypes[m.type]=(out.matTypes[m.type]||0)+1;
      }
      if(o.isSprite) out.sprites++; if(o.isPoints) out.points++;
    } else if(o.isLight) out.lights++; else if(o.isGroup) out.groups++;
  });
  out.byRoot = Object.entries(out.byRoot).sort((a,b)=>b[1].n-a[1].n).slice(0,22);
  return out;
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        await pg.goto('file://' + F, timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(2500)
        r = await pg.evaluate(JS)
        print(json.dumps(r, ensure_ascii=False, indent=0).replace('\n',' '))
        await b.close()
asyncio.run(main())
