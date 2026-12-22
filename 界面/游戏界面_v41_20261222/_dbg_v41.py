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
        await page.goto(Path(os.path.join(HERE, "万象世界_v41.html")).as_uri(), timeout=180000)
        await page.wait_for_function("window.__dao && window.__dao.Weather", timeout=90000)
        await page.wait_for_timeout(800)
        await page.evaluate("() => __dao.setZone('country')")
        await page.wait_for_timeout(3600)
        info1 = await page.evaluate("""() => { var inf=__dao.World.info(__dao.World.cur()); var arr=[]; inf.root.traverse(function(o){ if(o.userData && o.userData.tree){ var u=o.userData.tree; arr.push({x:+o.position.x.toFixed(2), z:+o.position.z.toFixed(2), sc:[+o.scale.x.toFixed(2),+o.scale.y.toFixed(2),+o.scale.z.toFixed(2)], cas: +u.ca.scale.x.toFixed(2), cami: u.ca.geometry.parameters.radius}); } }); arr.sort(function(a,b){ return Math.hypot(a.x-0,a.z-8)-Math.hypot(b.x-0,b.z-8); }); return { cam:__dao.cam.position.toArray().map(v=>+v.toFixed(2)), trees:arr.slice(0,6), n:arr.length }; }""")
        print("BEFORE", info1)
        await page.evaluate("() => __dao.Seasons.setSeason('spring', true)")
        await page.wait_for_timeout(1500)
        info2 = await page.evaluate("""() => { var inf=__dao.World.info(__dao.World.cur()); var arr=[]; inf.root.traverse(function(o){ if(o.userData && o.userData.tree){ var u=o.userData.tree; arr.push({x:+o.position.x.toFixed(2), z:+o.position.z.toFixed(2), sc:+o.scale.x.toFixed(3), rotz:+o.rotation.z.toFixed(3), cas:+u.ca.scale.x.toFixed(2)}); } }); arr.sort(function(a,b){ return Math.hypot(a.x-0,a.z-8)-Math.hypot(b.x-0,b.z-8); }); return { cam:__dao.cam.position.toArray().map(v=>+v.toFixed(2)), trees:arr.slice(0,6) }; }""")
        print("AFTER", info2)
        print("ERRS", errs[:5])
        await b.close()
asyncio.run(main())