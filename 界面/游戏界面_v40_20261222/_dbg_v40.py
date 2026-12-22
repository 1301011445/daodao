# -*- coding: utf-8 -*-
import os, asyncio
from pathlib import Path
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=EDGE, headless=True, args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--no-sandbox","--ignore-gpu-blocklist"])
        page = await b.new_page(viewport={"width": 1280, "height": 760})
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await page.goto(Path(os.path.join(HERE, "万象世界_v40.html")).as_uri(), timeout=180000)
        await page.wait_for_function("window.__dao && window.__dao.Seasons", timeout=90000)
        await page.wait_for_timeout(800)
        r = await page.evaluate("""(function(){
          __dao.setZone('country');
          __dao.Seasons.setSeason('winter', true);
          return new Promise(function(res){ setTimeout(function(){
            var inf = __dao.World.info(__dao.curZone()); var out = {}; var n=0;
            if (inf && inf.root) inf.root.traverse(function(o){ if(o.isMesh && o.material && o.material.color && n<400){ var h=o.material.color.getHexString(); var k=(o.geometry?o.geometry.type:'?'); out[h]=(out[h]||0)+1; n++; } });
            res({ state:__dao.Seasons.state(), colors:out });
          }, 2200); });
        })()""")
        print("STATE", r["state"])
        print("COLORS", sorted(r["colors"].items(), key=lambda x:-x[1])[:40])
        print("ERRS", errs[:5])
        await b.close()
asyncio.run(main())