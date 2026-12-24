# -*- coding: utf-8 -*-
import asyncio, json, sys
from playwright.async_api import async_playwright
F = '/home/user/Doubao/chats/38460479976583170/道副本游戏/' + (sys.argv[1] if len(sys.argv)>1 else '万象世界_v42.html')
JS = r"""() => {
  const scene = __dao.hero.parent;
  function cnt(o){ let n=0; o.traverse(c=>{ if(c.isMesh||c.isPoints||c.isSprite) n++; }); return n; }
  const rows = scene.children.map(c=>({name:(c.name||'')+'|'+c.type+'#'+c.id, n:cnt(c), vis:c.visible, kids:c.children.length}));
  const zones = Object.keys(window.__dao.zones||{}).map(k=>({k, n: window.__dao.zones[k] && window.__dao.zones[k].group ? cnt(window.__dao.zones[k].group) : (window.__dao.zones[k] && window.__dao.zones[k].root ? cnt(window.__dao.zones[k].root) : -1), vis: window.__dao.zones[k] && window.__dao.zones[k].group ? window.__dao.zones[k].group.visible : null}));
  return {rows, zones, cur: __dao.curZone};
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        await pg.goto('file://' + F, timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(2000)
        r = await pg.evaluate(JS)
        for x in r['rows']: print(x['n'], x['vis'], x['kids'], x['name'])
        print('zones:', json.dumps(r['zones'], ensure_ascii=False)[:600], 'cur', r['cur'])
        await b.close()
asyncio.run(main())
