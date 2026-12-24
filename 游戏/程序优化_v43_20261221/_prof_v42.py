# -*- coding: utf-8 -*-
# v4.3 程序优化：CDP CPU profile 采样，找出 v42 每帧最耗时的 JS 函数 + 渲染器负载
import asyncio, os, json, sys, collections
from playwright.async_api import async_playwright
F = '/home/user/Doubao/chats/38460479976583170/道副本游戏/' + (sys.argv[1] if len(sys.argv)>1 else '万象世界_v42.html')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('file://' + F, timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(3000)
        info = await pg.evaluate("""() => { const r = window.__dao.renderer || null; let o={}; try { const rd = document.querySelector('canvas'); } catch(e){}
          return { keys: Object.keys(window.__dao), status: (window.__dao.status ? window.__dao.status() : null) }; }""")
        print('DAO keys:', info['keys'])
        print('status:', json.dumps(info['status'])[:400])
        cdp = await pg.context.new_cdp_session(pg)
        await cdp.send('Profiler.enable')
        await cdp.send('Profiler.setSamplingInterval', {'interval': 500})
        # 按住 W 走 2 秒，让行走/碰撞/怪物 AI 逻辑都跑到
        await pg.keyboard.down('w'); await pg.wait_for_timeout(2500); await pg.keyboard.up('w')
        await pg.wait_for_timeout(500)
        await cdp.send('Profiler.start')
        await pg.keyboard.down('w'); await pg.wait_for_timeout(4000); await pg.keyboard.up('w')
        await pg.wait_for_timeout(2000)
        prof = await cdp.send('Profiler.stop')
        nodes = {n['id']: n for n in prof['profile']['nodes']}
        self_t = collections.Counter()
        for nid, cnt in zip([s for s in prof['profile']['samples']], range(10**9)):
            pass
        samples = prof['profile']['samples']; deltas = prof['profile']['timeDeltas']
        for sid, d in zip(samples, deltas):
            n = nodes.get(sid); 
            if not n: continue
            cf = n['callFrame']; name = cf['functionName'] or '(anon)'
            line = cf.get('lineNumber', -1); url = cf.get('url','')
            if '万象世界' in url or url=='' or 'file:' in url:
                self_t[(name, line+1)] += d/1000.0
        tot = sum(self_t.values())
        print('samples total ms %.0f' % tot)
        for (name, line), ms in self_t.most_common(28):
            print('%7.1f ms  %5.1f%%  %s @line %d' % (ms, ms*100.0/tot, name[:48], line))
        print('errs', len(errs), errs[:2])
        await b.close()
asyncio.run(main())
