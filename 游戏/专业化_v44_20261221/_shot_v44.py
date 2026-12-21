# -*- coding: utf-8 -*-
# v4.3 视觉回归：同机位下 v42 与 v43 逐场景截图并做像素差（合批不能改变画面）
import asyncio, os
from playwright.async_api import async_playwright
from PIL import Image, ImageChops
import numpy as np
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
W = '/home/user/道/游戏/专业化_v44_20261221/view'
ZONES = ['rain', 'temple', 'town', 'school', 'sea', 'city']
CAM = r"""() => {
  const r = __dao.renderer, sc = __dao.hero.parent, cam = __dao.cam, p = __dao.player, lk = __dao.look;
  const fx = Math.sin(lk.yaw), fz = Math.cos(lk.yaw);
  cam.position.set(p.x - fx*5.4, 2.55 + lk.pitch*2.6, p.z - fz*5.4);
  cam.lookAt(p.x + fx*3.0, 1.25, p.z + fz*3.0); cam.updateMatrixWorld(true);
}"""
async def shoot(pg, fn, vp, tag, zones):
    await pg.set_viewport_size(vp)
    await pg.goto('file://' + D + fn, timeout=180000)
    await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
    await pg.wait_for_timeout(1500)
    for z in zones:
        await pg.evaluate("(z) => __dao.World.setZone(z)", z)
        await pg.wait_for_timeout(1500)
        if tag == 'desktop': await pg.evaluate(CAM); await pg.wait_for_timeout(350)
        await pg.screenshot(path=os.path.join(W, '%s_%s_%s.png' % (tag, z, fn[-8:-5])))
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        for fn in ['万象世界_v43.html', '万象世界_v44.html']:
            await shoot(pg, fn, {'width':1280,'height':800}, 'desktop', ZONES)
            await shoot(pg, fn, {'width':390,'height':844}, 'mobile', ['rain'])
        print('errs', len(errs), errs[:2])
        for z in ZONES:
            a = np.asarray(Image.open(os.path.join(W, 'desktop_%s_v43.png' % z)).convert('RGB')).astype(np.float32)
            c = np.asarray(Image.open(os.path.join(W, 'desktop_%s_v44.png' % z)).convert('RGB')).astype(np.float32)
            d = np.abs(a - c)
            pct = float((d.max(axis=2) > 24).mean() * 100)
            Image.fromarray(np.clip(d.max(axis=2)*4,0,255).astype(np.uint8)).save(os.path.join(W, 'diff_desktop_%s.png' % z))
            print('%-8s mean|Δ|=%.3f  >24级的像素 %.2f%%' % (z, float(d.mean()), pct))
        a = np.asarray(Image.open(os.path.join(W, 'mobile_rain_v43.png')).convert('RGB')).astype(np.float32)
        c = np.asarray(Image.open(os.path.join(W, 'mobile_rain_v44.png')).convert('RGB')).astype(np.float32)
        print('mobile rain mean|Δ|=%.3f  >24级 %.2f%%' % (float(np.abs(a-c).mean()), float((np.abs(a-c).max(axis=2)>24).mean()*100)))
        await b.close()
asyncio.run(main())
