# -*- coding: utf-8 -*-
import asyncio, os, json, sys, time
from playwright.async_api import async_playwright
F = '/home/user/Doubao/chats/38460479976583170/道副本游戏/' + (sys.argv[1] if len(sys.argv)>1 else '万象世界_v42.html')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        t0=time.time()
        await pg.goto('file://' + F, timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        t_ready=time.time()-t0
        await pg.wait_for_timeout(2500)
        r = await pg.evaluate("""() => {
          const info = __dao.renderer.info;
          let meshes=0, sprites=0, lights=0, matSet=new Set(), geoSets=new Set(), visMeshes=0, tris=0;
          __dao.renderer; const sc = (__dao.hero && __dao.hero.parent) || null;
          return { calls: info.render.calls, triangles: info.render.triangles, frame: info.render.frame, points: info.render.points, lines: info.render.lines,
                   geometries: info.memory.geometries, textures: info.memory.textures, programs: info.programs ? info.programs.length : -1,
                   pixelRatio: __dao.renderer.getPixelRatio(), size: [__dao.renderer.domElement.width, __dao.renderer.domElement.height],
                   dpr: devicePixelRatio, heap: performance.memory ? performance.memory.usedJSHeapSize : -1,
                   ao: __dao.renderer.getContext().getContextAttributes().antialias };
        }""")
        print('ready_s=%.1f' % t_ready); print(json.dumps(r))
        # 帧率（SwiftShader 下仅作相对参考）
        f0 = await pg.evaluate('() => __dao.renderer.info.render.frame')
        await pg.wait_for_timeout(4000)
        f1 = await pg.evaluate('() => __dao.renderer.info.render.frame')
        print('frames in 4s: %d (%.1f fps, SwiftShader 软渲染)' % (f1-f0, (f1-f0)/4.0))
        # 查 __dao 上的调试面板
        print(await pg.evaluate('() => JSON.stringify(Object.keys(window.__dao).filter(k=>/perf|stat|fps/i.test(k)))'))
        await b.close()
asyncio.run(main())
