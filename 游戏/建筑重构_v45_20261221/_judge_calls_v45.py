# -*- coding: utf-8 -*-
# v4.3 程序优化判据：确定性机位（直接摆到 tick 的收敛机位）下，逐场景测 draw call / 三角面 / 对象数
import asyncio, json, sys
from playwright.async_api import async_playwright
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
ZONES = ['rain', 'mountain', 'stream', 'river', 'sea', 'sky', 'country', 'town', 'school', 'city', 'exotic', 'temple']
JS = r"""() => {
  const r = __dao.renderer, sc = __dao.hero.parent, cam = __dao.cam, p = __dao.player, lk = __dao.look;
  const fx = Math.sin(lk.yaw), fz = Math.cos(lk.yaw);
  cam.position.set(p.x - fx*5.4, 2.55 + lk.pitch*2.6, p.z - fz*5.4);
  cam.lookAt(p.x + fx*3.0, 1.25, p.z + fz*3.0);
  cam.updateMatrixWorld(true);
  r.info.autoReset = true;
  r.render(sc, cam);
  const i = r.info.render;
  let meshes=0; sc.traverse(o=>{ if(o.isMesh) meshes++; });
  return { calls:i.calls, tris:i.triangles, meshes:meshes, geos:r.info.memory.geometries, progs:r.info.programs?r.info.programs.length:-1 };
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        res = {}
        for fn in ['万象世界_v44.html', '万象世界_v45.html']:
            pg = await b.new_page(viewport={'width':1280,'height':800})
            errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
            logs=[]; warns=[]; pg.on('console', lambda m: logs.append(m.text[:120]) if m.type=='info' else (warns.append(m.text[:200]) if m.type in ('warning','error') else None))
            await pg.goto('file://' + D + fn, timeout=180000)
            await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
            await pg.wait_for_timeout(1200)
            rows = {}
            for z in ZONES:
                await pg.evaluate("(z) => __dao.World.setZone(z)", z)
                await pg.wait_for_timeout(1300)
                rows[z] = await pg.evaluate(JS)
            res[fn] = (rows, errs, logs, warns)
            await pg.close()
        a = res['万象世界_v44.html'][0]; c = res['万象世界_v45.html'][0]
        print('%-9s %10s %10s %7s   %10s %10s' % ('zone', 'calls v44', 'calls v45', 'Δ', 'tris v44', 'tris v45'))
        tc0=tc1=tt0=tt1=0
        for z in ZONES:
            x, y = a[z], c[z]; tc0+=x['calls']; tc1+=y['calls']; tt0+=x['tris']; tt1+=y['tris']
            print('%-9s %10d %10d %7.0f%%   %10d %10d' % (z, x['calls'], y['calls'], (y['calls']-x['calls'])*100.0/x['calls'], x['tris'], y['tris']))
        print('%-9s %10d %10d %7.0f%%   %10d %10d' % ('TOTAL', tc0, tc1, (tc1-tc0)*100.0/tc0, tt0, tt1))
        print('errs v44', len(res['万象世界_v44.html'][1]), 'v45', len(res['万象世界_v45.html'][1]), res['万象世界_v45.html'][1][:2])
        print('warns v45:', len(res['万象世界_v45.html'][3]), res['万象世界_v45.html'][3][:6])
        ls = res['万象世界_v45.html'][2]
        print('rig logs:', len([l for l in ls if 'rig' in l]), '| story/static:', len([l for l in ls if 'rigStory' in l or 'rigStatic' in l]))
        [print('  ', l) for l in ls if 'rig' in l and ('Story' in l or 'Static' in l or 'Monster' in l)][:30]
        ls2 = res['万象世界_v45.html'][2]
        print('RIGLOG|monster=%d|life=%d|walk=%d' % (len([l for l in ls2 if 'rigMonster]' in l]), len([l for l in ls2 if 'rigLife]' in l]), len([l for l in ls2 if 'rigWalk]' in l])))
        await b.close()
asyncio.run(main())
