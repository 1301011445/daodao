# -*- coding: utf-8 -*-
# v4.5 探针：牌坊从 busy 释放后是否被 Bake.rain 合批、合批网格是否仍挂在 gate 下（开锁动画/发光照旧）
import asyncio, os, json
from playwright.async_api import async_playwright
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
W = '/home/user/道/游戏/建筑重构_v45_20261221/view'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('file://' + D + '万象世界_v45.html', timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(1500)
        info = await pg.evaluate("""() => {
          const g = __dao.gate; const kids = g.children.map(c => ({ n: c.name, mats: Array.isArray(c.material)?'arr':(c.material && c.material.type), tris: c.geometry && c.geometry.index ? c.geometry.index.count/3 : (c.geometry? c.geometry.attributes.position.count/3 : -1) }));
          const st = window.__bakeRainStats || null;
          return { n: g.children.length, kids: kids, y0: g.position.y, groups: st ? st.groups.map(x => x.before + '→' + x.after) : null, singles: st && st.singles ? st.singles.before + '→' + st.singles.after : null };
        }""")
        print(json.dumps(info, ensure_ascii=False, indent=1)[:1500])
        # 模拟开锁：门整体上移 + 子材质自发光拉高（与 openGate 同逻辑）
        await pg.evaluate("""() => { __dao.gate.position.y = 6.2; __dao.gate.children.forEach(function(c){ if (c.material) c.material.emissiveIntensity = 1.2; }); }""")
        await pg.wait_for_timeout(500)
        await pg.screenshot(path=os.path.join(W, 'v45_gate_open.png'))
        info2 = await pg.evaluate("() => ({ y: __dao.gate.position.y, kids: __dao.gate.children.length, e: __dao.gate.children.map(function(c){ return c.material ? c.material.emissiveIntensity : null; }) })")
        print('after open-like:', info2)
        print('errs', len(errs), errs[:3])
        await b.close()
asyncio.run(main())