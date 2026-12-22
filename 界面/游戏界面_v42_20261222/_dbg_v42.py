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
        page.on("pageerror", lambda e: print("PAGEERR", str(e)[:300]))
        await page.goto(Path(os.path.join(HERE, "万象世界_v42.html")).as_uri(), timeout=180000)
        await page.wait_for_function("window.__dao && window.__dao.DayNight && window.__dao.Weather", timeout=90000)
        await page.wait_for_timeout(800)
        ev = page.evaluate
        await ev("() => { __dao.DayNight.setPhase('day', true); __dao.setZone('country'); }")
        await page.wait_for_timeout(3600)
        await ev("() => { __dao.Seasons.setSeason('summer', true); }"); await page.wait_for_timeout(1400)
        await ev("() => { __dao.Weather.setWeather('clear', true); }"); await page.wait_for_timeout(700)
        print("DAY", await ev("() => __dao.Weather.probe()"))
        await ev("() => __dao.DayNight.setPhase('night', true)"); await page.wait_for_timeout(800)
        print("NIGHT1", await ev("() => __dao.Weather.probe()"))
        r = await ev("""() => { var bg=scene.background; var cx=bg.image.getContext('2d'); var pt=cx.getImageData(1,0,1,1).data, pb=cx.getImageData(1,255,1,1).data;
           return { w:__dao.Weather.cur(), top:[pt[0],pt[1],pt[2]], bot:[pb[0],pb[1],pb[2]], dn: __dao.DayNight.state() }; }""")
        print("RAW", r)
        await ev("() => __dao.DayNight.setPhase('day', true)"); await page.wait_for_timeout(600)
        await ev("() => __dao.DayNight.setPhase('night', true)"); await page.wait_for_timeout(800)
        print("NIGHT2", await ev("() => __dao.Weather.probe()"))
        await b.close()
asyncio.run(main())