# -*- coding: utf-8 -*-
import os, asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
async def main():
    fn = sys.argv[1] if len(sys.argv) > 1 else "万象世界_v41.html"
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=EDGE, headless=True, args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--no-sandbox","--ignore-gpu-blocklist"])
        page = await b.new_page(viewport={"width": 1280, "height": 760})
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await page.goto(Path(os.path.join(HERE, fn)).as_uri(), timeout=180000)
        await page.wait_for_function("window.__dao && window.__dao.World", timeout=90000)
        await page.wait_for_timeout(800)
        await page.evaluate("() => __dao.setZone('country')")
        for k in range(6):
            await page.wait_for_timeout(1200)
            r = await page.evaluate("() => ({ p:[+__dao.player.x.toFixed(2), +__dao.player.z.toFixed(2)], yaw:+__dao.look.yaw.toFixed(3), pitch:+__dao.look.pitch.toFixed(3), cam:__dao.cam.position.toArray().map(v=>+v.toFixed(2)), w: window.__dao.Weather ? __dao.Weather.state() : null })")
            print(k, r)
        print("ERRS", errs[:5])
        await b.close()
asyncio.run(main())