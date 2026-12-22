# -*- coding: utf-8 -*-
import os, asyncio
from pathlib import Path
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
JS = r"""
(function(){
  function probe(zone, season, filter){
    return new Promise(function(res){
      __dao.setZone(zone);
      setTimeout(function(){
        __dao.Seasons.setSeason(season, true);
        setTimeout(function(){
          var inf = __dao.World.info(__dao.curZone()); var out = [];
          inf.root.traverse(function(o){ if (o.isMesh && o.material && o.material.color && filter(o)) out.push({ g:(o.geometry?o.geometry.type:'?'), c:o.material.color.getHexString(), v:o.visible, sb:o.material.userData.__sb }); });
          res({ state:__dao.Seasons.state(), meshes:out.slice(0,25) });
        }, 2000);
      }, 3000);
    });
  }
  window.__probe = probe; return 1;
})()
"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=EDGE, headless=True, args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--no-sandbox","--ignore-gpu-blocklist"])
        page = await b.new_page(viewport={"width": 1000, "height": 700})
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await page.goto(Path(os.path.join(HERE, "万象世界_v40.html")).as_uri(), timeout=180000)
        await page.wait_for_function("window.__dao && window.__dao.Seasons", timeout=90000)
        await page.wait_for_timeout(600)
        await page.evaluate(JS)
        r = await page.evaluate("() => __probe('school', 'winter', function(o){ return o.geometry.type==='PlaneGeometry'; })")
        print("SCHOOL", r["state"]); [print("  ", m) for m in r["meshes"][:8]]
        r = await page.evaluate("""() => { __dao.setZone('temple'); return new Promise(r => setTimeout(()=>{ __dao.Seasons.setSeason('spring', true); setTimeout(()=>{
            var inf=__dao.World.info(__dao.curZone()), out=[];
            inf.root.traverse(function(o){ if(o.userData && o.userData.tree){ var u=o.userData.tree; out.push({ flower:u.flower, flv:u.fl.visible, n:u.fl.children.length, pos:o.position.toArray().map(function(v){return +v.toFixed(1)}), s: [u.fl.children[0]? +u.fl.children[0].position.x.toFixed(2):null, u.fl.children[0]? +u.fl.children[0].position.y.toFixed(2):null], col: u.fl.children[0]? u.fl.children[0].material.color.getHexString():null }); } });
            r(out); }, 1500); }, 3000)); }""")
        print("TEMPLE_SPRING_TREES", r)
        print("ERRS", errs[:4])
        await b.close()
asyncio.run(main())