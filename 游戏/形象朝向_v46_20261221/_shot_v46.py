# -*- coding: utf-8 -*-
# v4.6 形象朝向：截 v45(旧：默认正面/ S 翻正面) 与 v46(新：默认背面 / S 仍背面 / 3D 不转身) 对照
import asyncio, os
from playwright.async_api import async_playwright
from PIL import Image
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
W = '/home/user/道/游戏/形象朝向_v46_20261221/view/'

async def run(p, fname, tag, keys_seq):
    b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
    pg = await b.new_page(viewport={'width':1280,'height':800})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.goto('file://' + D + fname, timeout=180000)
    await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
    await pg.wait_for_timeout(1800)
    out = {}
    await pg.screenshot(path=os.path.join(W, '%s_出生待机.png' % tag))
    out['init'] = await pg.evaluate("() => ({face: __dao.anim.face, sx: +__dao.sprite.scale.x.toFixed(3)})")
    for key, name in keys_seq:
        await pg.keyboard.down(key)
        try:
            await pg.wait_for_function('() => __dao.player.speed > 0.6', timeout=8000)
        except Exception:
            pass
        await pg.wait_for_timeout(700)
        await pg.screenshot(path=os.path.join(W, '%s_按%s_%s.png' % (tag, key.upper(), name)))
        out[key] = await pg.evaluate("() => ({face: __dao.anim.face, sx: +__dao.sprite.scale.x.toFixed(3), use2D: window.__use2D})")
        await pg.keyboard.up(key)
        await pg.wait_for_function('() => __dao.player.speed < 0.2', timeout=8000)
        await pg.wait_for_timeout(300)
    # 3D 模式：按 S（旧版转身面向镜头，新版仍背对）
    await pg.evaluate("() => { window.__use2D = false; __dao.anim.heroYaw = null; __dao.anim.faceRel = null; __dao.anim.moveYaw = null; }")
    await pg.wait_for_timeout(500)
    await pg.keyboard.down('s')
    await pg.wait_for_timeout(1800)
    await pg.screenshot(path=os.path.join(W, '%s_3D_按S后退.png' % tag))
    out['3d_s'] = await pg.evaluate("() => { var a = __dao.anim.heroYaw, l = __dao.look.yaw; var d = a - l; while (d > Math.PI) d -= 2*Math.PI; while (d < -Math.PI) d += 2*Math.PI; return +d.toFixed(2); }")
    await pg.keyboard.up('s')
    print(tag, out, 'errs', len(errs), errs[:2])
    await b.close()

async def main():
    os.makedirs(W, exist_ok=True)
    async with async_playwright() as p:
        seq = [('w', '前进'), ('s', '后退'), ('d', '右移')]
        await run(p, '万象世界_v45.html', 'v45', seq)
        await run(p, '万象世界_v46.html', 'v46', seq)
    # 拼对照图（左 v45 / 右 v46）
    for nm, outn in [('出生待机', '对比_出生待机_v45左_v46右.png'), ('按S_后退', '对比_按S后退_v45左_v46右.png'), ('按W_前进', '对比_按W前进_v45左_v46右.png'), ('按D_右移', '对比_按D右移_v45左_v46右.png'), ('3D_按S后退', '对比_3D按S后退_v45左_v46右.png')]:
        a = Image.open(W + 'v45_%s.png' % nm).convert('RGB'); b = Image.open(W + 'v46_%s.png' % nm).convert('RGB')
        # 只留中间人物区域放大便于看（裁 x 380..900, y 120..760）
        ca = a.crop((380, 120, 900, 760)); cb = b.crop((380, 120, 900, 760))
        w, h = ca.size
        c = Image.new('RGB', (w * 2 + 12, h), (20, 24, 30)); c.paste(ca, (0, 0)); c.paste(cb, (w + 12, 0))
        c.save(W + outn)
        print('saved', outn, c.size)
asyncio.run(main())
