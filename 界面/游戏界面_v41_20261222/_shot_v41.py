# -*- coding: utf-8 -*-
# v4.1 天候截图：python _shot_v41.py country:summer:sun country:summer:rain ...
import sys, os, asyncio
from pathlib import Path
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
OUT = os.path.join(HERE, "view"); os.makedirs(OUT, exist_ok=True)

async def main():
    specs = sys.argv[1:] or ["country:spring:warm", "country:summer:sun", "country:summer:overcast", "country:summer:wind", "country:summer:rain", "country:winter:snow"]
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=EDGE, headless=True, args=[
            "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-sandbox", "--ignore-gpu-blocklist",
            "--allow-file-access-from-files", "--disable-web-security"])
        page = await b.new_page(viewport={"width": 1280, "height": 760})
        errs = []
        page.on("pageerror", lambda e: errs.append("[pageerror] " + str(e)[:400]))
        page.on("console", lambda m: errs.append("[console.%s] %s" % (m.type, m.text[:300])) if m.type == "error" else None)
        url = Path(os.path.join(HERE, "万象世界_v41.html")).as_uri()
        await page.goto(url, timeout=180000)
        try:
            await page.wait_for_function("window.__dao && window.__dao.World && window.__dao.Seasons && window.__dao.Weather", timeout=90000)
        except Exception as e:
            print("WAIT_FAIL", e); print("ERRS", errs[:8]); await b.close(); return
        await page.wait_for_timeout(1500)
        print("TITLE", await page.title())
        print("STATE0", await page.evaluate("() => ({ s:__dao.Seasons.state(), w:__dao.Weather.state(), cur:__dao.World.cur() })"))
        for spec in specs:
            q = (spec.split(":") + ["winter", "auto"])[:3]
            zone, season, wx = q
            await page.evaluate("(function(){ try { __dao.setZone(%r); } catch(e){} })()" % (zone,))
            # 等跟拍相机到位（从入场位平滑拉到位），避免帧率不同导致取景远近不一
            for _w in range(26):
                await page.wait_for_timeout(500)
                try:
                    ok = await page.evaluate("() => Math.abs(__dao.cam.position.z - (__dao.player.z + 5.4)) < 0.22 && Math.abs(__dao.cam.position.x - __dao.player.x) < 0.22")
                    if ok: break
                except Exception: pass
            await page.wait_for_timeout(400)
            await page.evaluate("(function(){ try { __dao.Seasons.setSeason(%r, true); } catch(e){} })()" % (season,))
            await page.wait_for_timeout(800)
            r = await page.evaluate("(function(){ try { __dao.Weather.setWeather(%r, true); return { w:__dao.Weather.state(), p:__dao.Weather.probe(), s:__dao.Seasons.cur() }; } catch(e){ return { err:String(e) }; } })()" % (wx,))
            await page.wait_for_timeout(1300)
            await page.wait_for_timeout(2600)
            name = "天候_%s_%s_%s.png" % (zone, season, wx)
            await page.screenshot(path=os.path.join(OUT, name))
            print("SHOT", name, r)
        print("ERRS", len(errs)); [print("  ", e[:300]) for e in errs[:10]]
        await b.close()

asyncio.run(main())