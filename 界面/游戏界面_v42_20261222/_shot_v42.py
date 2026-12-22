# -*- coding: utf-8 -*-
# v4.2 昼夜截图：python _shot_v42.py country:summer:clear:dawn country:summer:clear:night ...
# 参数：zone:season:weather:phase
import sys, os, asyncio
from pathlib import Path
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
OUT = os.path.join(HERE, "view"); os.makedirs(OUT, exist_ok=True)

SPECS = [
    "country:summer:clear:dawn", "country:summer:clear:day", "country:summer:clear:dusk", "country:summer:clear:night",
    "country:winter:snow:night",
    "temple:spring:clear:dawn", "sea:summer:sun:day", "sea:summer:clear:dusk", "school:spring:warm:dawn",
    "town:summer:clear:day", "town:autumn:clear:night", "city:summer:clear:dusk", "city:summer:clear:night",
    "exotic:summer:clear:day", "mountain:autumn:clear:dawn", "river:spring:rain:night", "sky:summer:clear:night",
    "lake:spring:warm:day", "lake:summer:sun:day", "lake:summer:clear:dusk", "lake:summer:clear:night", "lake:winter:snow:day",
]

async def main():
    specs = sys.argv[1:] or SPECS
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=EDGE, headless=True, args=[
            "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-sandbox", "--ignore-gpu-blocklist",
            "--allow-file-access-from-files", "--disable-web-security"])
        page = await b.new_page(viewport={"width": 1280, "height": 760})
        errs = []
        page.on("pageerror", lambda e: errs.append("[pageerror] " + str(e)[:400]))
        page.on("console", lambda m: errs.append("[console.%s] %s" % (m.type, m.text[:300])) if m.type == "error" else None)
        await page.goto(Path(os.path.join(HERE, "万象世界_v42.html")).as_uri(), timeout=180000)
        try:
            await page.wait_for_function("window.__dao && window.__dao.World && window.__dao.Seasons && window.__dao.Weather && window.__dao.DayNight", timeout=90000)
        except Exception as e:
            print("WAIT_FAIL", e); print("ERRS", errs[:8]); await b.close(); return
        await page.wait_for_timeout(1500)
        print("TITLE", await page.title())
        for spec in specs:
            q = (spec.split(":") + ["winter", "auto", "day"])[:4]
            zone, season, wx, ph = q
            await page.evaluate("(function(){ try { __dao.setZone(%r); } catch(e){} })()" % (zone,))
            for _w in range(28):
                await page.wait_for_timeout(500)
                try:
                    ok = await page.evaluate("() => Math.abs(__dao.cam.position.z - (__dao.player.z + 5.4)) < 0.22 && Math.abs(__dao.cam.position.x - __dao.player.x) < 0.22")
                    if ok: break
                except Exception: pass
            await page.wait_for_timeout(400)
            await page.evaluate("(function(){ try { __dao.Seasons.setSeason(%r, true); } catch(e){} })()" % (season,))
            await page.wait_for_timeout(700)
            await page.evaluate("(function(){ try { __dao.DayNight.setPhase(%r, true); } catch(e){} })()" % (ph,))
            await page.wait_for_timeout(500)
            r = await page.evaluate("(function(){ try { __dao.Weather.setWeather(%r, true); return { w:__dao.Weather.state(), d:__dao.DayNight.state(), s:__dao.Seasons.cur() }; } catch(e){ return { err:String(e) }; } })()" % (wx,))
            await page.wait_for_timeout(1300)
            await page.wait_for_timeout(2600)
            name = "昼夜_%s_%s_%s_%s.png" % (zone, season, wx, ph)
            await page.screenshot(path=os.path.join(OUT, name))
            print("SHOT", name, r.get("d"), r.get("w", {}).get("sun"), r.get("w", {}).get("clouds"))
        print("ERRS", len(errs)); [print("  ", e[:300]) for e in errs[:10]]
        await b.close()

asyncio.run(main())