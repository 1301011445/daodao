# -*- coding: utf-8 -*-
# v4.3 程序优化：多场景实测 draw call / 三角面 / 报错（v42 基线 vs v43）
import asyncio, json, sys, time
from playwright.async_api import async_playwright
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
ZONES = ['rain', 'school', 'temple', 'river', 'sea', 'town', 'city', 'mountain']
async def bench(pg, fname):
    logs = []
    pg.on('console', lambda m: logs.append(m.type + ':' + m.text[:120]))
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.goto('file://' + D + fname, timeout=180000)
    await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
    await pg.wait_for_timeout(2500)
    rows = []
    for z in ZONES:
        await pg.evaluate("(z) => __dao.World.setZone(z)", z)
        await pg.wait_for_timeout(2600)
        r = await pg.evaluate("""() => { const i = __dao.renderer.info; let m=0; __dao.hero.parent.traverse(o=>{ if(o.isMesh) m++; });
          return { calls:i.render.calls, tris:i.render.triangles, meshes:m, geos:i.memory.geometries, tex:i.memory.textures, progs:i.programs?i.programs.length:-1, heap: performance.memory?performance.memory.usedJSHeapSize:-1 }; }""")
        rows.append((z, r))
    out = {'file': fname, 'errs': errs, 'rows': rows, 'bake_logs': [l for l in logs if 'Bake' in l][:20]}
    await pg.evaluate("() => { try { __dao.World.setZone('rain'); } catch(e){} }")
    await pg.wait_for_timeout(600)
    return out
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        for fn in ['万象世界_v42.html', '万象世界_v43.html']:
            pg = await b.new_page(viewport={'width':1280,'height':800})
            o = await bench(pg, fn)
            print('==', fn, 'errs', len(o['errs']), o['errs'][:2])
            for z, r in o['rows']: print('  %-9s calls=%4d tris=%7d meshes=%4d geos=%4d progs=%d heap=%.1fMB' % (z, r['calls'], r['tris'], r['meshes'], r['geos'], r['progs'], r['heap']/1e6))
            if o['bake_logs']: print('  logs:', o['bake_logs'][:14])
            await pg.close()
        await b.close()
asyncio.run(main())
