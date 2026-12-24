#!/opt/python3.12/bin/python3 -X utf8
"""角色影棚截图：python shot_studio.py <kind> [yaw] [pose] [h]
输出 view/studio_<kind>[_<yaw>].png；打印控制台错误。"""
import sys, os, asyncio, urllib.parse
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
CHROME = '/usr/local/bin/chromium'

async def main():
    kinds = sys.argv[1:] or ['elf', 'mage', 'zombie', 'immortal']
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, headless=True, args=[
            '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox', '--ignore-gpu-blocklist'])
        for spec in kinds:
            parts = spec.split(':')
            kind = parts[0]; yaw = float(parts[1]) if len(parts) > 1 else 0.30
            pose = parts[2] if len(parts) > 2 else ''
            name = 'studio_%s%s.png' % (kind, '' if abs(yaw - 0.30) < 1e-6 else ('_y%.2f' % yaw) + (('_' + pose) if pose else ''))
            page = await b.new_page(viewport={'width': 760, 'height': 900})
            errs = []
            page.on('console', lambda m: errs.append('[%s] %s' % (m.type, m.text)) if m.type in ('error', 'warning') else None)
            page.on('pageerror', lambda e: errs.append('[pageerror] %s' % e))
            url = 'file://' + urllib.parse.quote(os.path.join(HERE, 'studio.html')) + '?k=%s&yaw=%s' % (kind, yaw)
            if pose: url += '&pose=' + pose
            await page.goto(url)
            await page.wait_for_timeout(2200)
            ok = await page.evaluate("!!(window.__studio && window.__studio.rig)")
            out = os.path.join(HERE, 'view', name)
            if ok:
                await page.locator('canvas').screenshot(path=out)
                bb = await page.evaluate("(function(){var b=window.__studio.bb;return [b.min.toArray().map(function(v){return +v.toFixed(2)}), b.max.toArray().map(function(v){return +v.toFixed(2)})];})()")
                print('SHOT', name, 'ok bb', bb)
            else:
                print('FAIL', kind, errs[:6])
            for e in errs[:4]:
                print('  ', e[:300])
            await page.close()
        await b.close()

asyncio.run(main())