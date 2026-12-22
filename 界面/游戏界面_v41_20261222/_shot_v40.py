# -*- coding: utf-8 -*-
# v4.0 四时截图：E:\Python313\python.exe -X utf8 _shot_v40.py country:spring country:summer ...
import sys, os, asyncio, urllib.parse
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
OUT = os.path.join(HERE, "view"); os.makedirs(OUT, exist_ok=True)

async def main():
    specs = sys.argv[1:] or ["country:spring", "country:summer", "country:autumn", "country:winter"]
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=EDGE, headless=True, args=[
            "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-sandbox", "--ignore-gpu-blocklist",
            "--allow-file-access-from-files", "--disable-web-security"])
        page = await b.new_page(viewport={"width": 1280, "height": 760})
        errs = []
        page.on("pageerror", lambda e: errs.append("[pageerror] " + str(e)[:400]))
        page.on("console", lambda m: errs.append("[console.%s] %s" % (m.type, m.text[:300])) if m.type == "error" else None)
        from pathlib import Path; url = Path(os.path.join(HERE, "万象世界_v40.html")).as_uri()
        print("GOTO", url[:110])
        await page.goto(url, timeout=180000)
        try:
            await page.wait_for_function("window.__dao && window.__dao.World && window.__dao.Seasons", timeout=90000)
        except Exception as e:
            print("WAIT_FAIL", e); print("ERRS", errs[:8]); await b.close(); return
        await page.wait_for_timeout(1500)
        print("STATE0", await page.evaluate("() => ({ s:__dao.Seasons.state(), cur:__dao.curZone(), title:document.title.slice(0,40) })"))
        for spec in specs:
            zone, season = (spec.split(":") + ["winter"])[:2]
            await page.evaluate("(function(){ try { __dao.setZone(%r); } catch(e){} })()" % (zone,))
            await page.wait_for_timeout(4200)
            r = await page.evaluate("(function(){ try { __dao.Seasons.setSeason(%r, true); return __dao.Seasons.state(); } catch(e){ return {err:String(e)}; } })()" % (season,))
            await page.wait_for_timeout(2300)
            name = "四时_%s_%s.png" % (zone, season)
            await page.screenshot(path=os.path.join(OUT, name))
            amb = await page.evaluate("(function(){ try { return __dao.Amb.cur(); } catch(e){ return 'x'; } })()")
            print("SHOT", name, r, "amb", amb)
        print("ERRS", len(errs)); [print("  ", e[:260]) for e in errs[:10]]
        await b.close()

asyncio.run(main())