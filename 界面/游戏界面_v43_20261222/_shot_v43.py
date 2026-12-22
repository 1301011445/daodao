# -*- coding: utf-8 -*-
# v4.3 实时生态/形象随生态 截图：python _shot_v43.py zone:season:weather:phase:hour:temp[:3d] ...
import sys, os, asyncio
from pathlib import Path
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
OUT = os.path.join(HERE, "view"); os.makedirs(OUT, exist_ok=True)

SPECS = [
    "country:winter:snow:day:12:0",
    "country:summer:rain:day:12:26",
    "lake:summer:sun:day:13:31",
    "lake:winter:snow:dusk:17.5:-1",
    "lake:summer:clear:night:21:27",
    "town:autumn:clear:night:22:12",
    "city:summer:rain:dusk:17.8:24",
    "country:spring:clear:dawn:6.5:12",
    "rain:winter:clear:night:22:8",
    "lake:spring:warm:day:12:20",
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
        await page.goto(Path(os.path.join(HERE, "万象世界_v43.html")).as_uri(), timeout=180000)
        try:
            await page.wait_for_function("window.__dao && window.__dao.World && window.__dao.Seasons && window.__dao.Weather && window.__dao.DayNight && window.__dao.Live && window.__dao.EcoLook", timeout=90000)
        except Exception as e:
            print("WAIT_FAIL", e); print("ERRS", errs[:8]); await b.close(); return
        await page.wait_for_timeout(1500)
        print("TITLE", await page.title())
        # 关实时自动驱动，改用 mock 钟点/温度驱动形象（截图可复现）
        await page.evaluate("() => __dao.Live.setMock({enabled:false, hour:12, sunrise:'06:55', sunset:'17:33', temp:15})")
        for spec in specs:
            q = (spec.split(":") + ["winter", "auto", "day", "12", "15"])[:6]
            zone, season, wx, ph, hr, tp = q
            use3d = (len(spec.split(":")) > 6 and spec.split(":")[6] == "3d")
            await page.evaluate("(function(){ try { window.__use2D = %s; __dao.setZone(%r); } catch(e){} })()" % ("false" if use3d else "true", zone))
            for _w in range(28):
                await page.wait_for_timeout(500)
                try:
                    ok = await page.evaluate("() => Math.abs(__dao.cam.position.z - (__dao.player.z + 5.4)) < 0.22 && Math.abs(__dao.cam.position.x - __dao.player.x) < 0.22")
                    if ok: break
                except Exception: pass
            await page.wait_for_timeout(400)
            await page.evaluate("(function(){ try { __dao.Live.setMock({enabled:false, hour:%s, sunrise:'06:55', sunset:'17:33', temp:%s}); __dao.Seasons.setSeason(%r, true); } catch(e){} })()" % (hr, tp, season))
            await page.wait_for_timeout(700)
            await page.evaluate("(function(){ try { __dao.DayNight.setPhase(%r, true); } catch(e){} })()" % (ph,))
            await page.wait_for_timeout(500)
            r = await page.evaluate("(function(){ try { __dao.Weather.setWeather(%r, true); return { w:__dao.Weather.state(), d:__dao.DayNight.state(), s:__dao.Seasons.cur(), eco:__dao.EcoLook.probe() }; } catch(e){ return { err:String(e) }; } })()" % (wx,))
            await page.wait_for_timeout(1300)
            await page.wait_for_timeout(2800)
            r2 = await page.evaluate("() => __dao.EcoLook.probe()")
            name = "生态_%s_%s_%s_%s%s.png" % (zone, season, wx, ph, "_3d" if use3d else "")
            await page.screenshot(path=os.path.join(OUT, name))
            print("SHOT", name, r.get("d", {}).get("phase"), r2)
        print("ERRS", len(errs)); [print("  ", e[:300]) for e in errs[:10]]
        await b.close()

asyncio.run(main())