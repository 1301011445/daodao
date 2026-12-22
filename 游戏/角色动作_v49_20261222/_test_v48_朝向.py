# -*- coding: utf-8 -*-
# v4.6 形象朝向判据：主角形象（2D 立绘 + 3D 主角）永不面对镜头
#   默认/待机=背面；W=背面；S=背面(倒退)；A/D=侧身；切角色/切场景=背面；3D 转镜头仍背对
# 输出：F46|n=|pass=|fail=|FAIL_GATES|PASS/FAIL
import asyncio, os, io, json
from playwright.async_api import async_playwright

D = '/home/user/Doubao/chats/38460479976583170/道副本游戏'
W = '/home/user/道/游戏/行人重构_v48_20261221'
GATES = []

async def main():
    ok, bad = [], []
    def chk(cond, tag):
        (ok if cond else bad).append(tag)

    src = io.open(os.path.join(D, '万象世界_v48.html'), encoding='utf-8').read()
    chk("anim.face == null || anim.face === 'front'){ anim.face = 'back'" in src, 'S1 2D 立绘默认朝向 = 背面（正面初值已移除）')
    chk("anim.face = (mvF > 0) ? 'back' : 'front'" not in src and "anim.face = 'front'" not in src, 'S2 源码不再把 2D 立绘翻到正面')
    chk("anim.faceRel" in src and "Math.atan2(Math.sin(look.yaw)*mvF" not in src, 'S3 3D 主角朝向改为相对视线 faceRel（±90° 内）')
    chk("map:texDirGirlBack," in src and "sprite.scale.set(DIR_GIRL_BACK_SX" in src, 'S4 初始 sprite 贴图/尺寸=背面立绘')
    chk("anim.face = 'back'; anim.faceFlip = 1; anim.faceRel = 0; anim.heroYaw = null;" in src, 'S5 切场景重置为背面')

    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium',
            args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1000, 'height': 760})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.goto('file://' + os.path.join(D, '万象世界_v48.html'), timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(1200)

        RD = "() => { var s = __dao.sprite; return { uid: s.material.map.uuid, sx: +s.scale.x.toFixed(3), face: __dao.anim.face, flip: __dao.anim.faceFlip, mode: __dao.anim.mode }; }"

        # ---- F1 出生/待机：背面立绘 ----
        await pg.evaluate("() => { __dao.pstat.dead = false; __dao.pstat.hp = 100; window.__use2D = true; }")
        await pg.wait_for_timeout(700)
        r0 = await pg.evaluate(RD)
        chk(r0['face'] == 'back' and abs(r0['sx'] - 1.09) < 0.02, 'F1 出生/待机：2D 立绘=背面（背对镜头）sx=%.3f face=%s' % (r0['sx'], r0['face']))
        backUid = r0['uid']

        # ---- F2–F5：2D 立绘按控制方向（W 背 / S 也背 / A 左 / D 右） ----
        res2 = {}
        for key in ['a', 'w', 's', 'd']:
            await pg.keyboard.down(key)
            try:
                await pg.wait_for_function('() => __dao.player.speed > 0.6', timeout=8000)
            except Exception:
                pass
            await pg.wait_for_timeout(600)
            w0 = await pg.evaluate(RD)
            await pg.keyboard.up(key)
            await pg.wait_for_function('() => __dao.player.speed < 0.2', timeout=8000)
            await pg.wait_for_timeout(250)
            s0 = await pg.evaluate(RD)
            res2[key] = {'same': w0['uid'] == s0['uid'], 'sx': s0['sx'], 'face': s0['face'], 'uid': s0['uid'], 'wf': w0['face'], 'wuid': w0['uid']}
        chk(res2['a']['same'] and res2['a']['sx'] < 0 and res2['a']['face'] == 'side', 'F2 A 左移：侧身朝左（镜像）并停步保持 %s' % {k: res2['a'][k] for k in ('face', 'sx', 'same')})
        chk(res2['d']['same'] and res2['d']['sx'] > 0 and res2['d']['face'] == 'side', 'F3 D 右移：侧身朝右并停步保持 %s' % {k: res2['d'][k] for k in ('face', 'sx', 'same')})
        chk(res2['w']['wf'] == 'back' and res2['w']['face'] == 'back' and res2['w']['wuid'] == backUid and res2['w']['same'], 'F4 W 前行：背面立绘，停步保持背面')
        chk(res2['s']['wf'] == 'back' and res2['s']['face'] == 'back' and res2['s']['wuid'] == backUid and res2['s']['same'], 'F5 S 后退：仍背面立绘（倒退走，不翻正面）')
        chk(bool(res2['d']['wuid']) and res2['d']['wuid'] == res2['a']['wuid'] and res2['d']['wuid'] != backUid and res2['d']['sx'] > 0 and res2['a']['sx'] < 0, 'F5b 左右侧身共用同一侧面贴图（uid 相同）并镜像缩放')

        # ---- F6 切角色：按当前朝向换四向贴图，不回落到正面站姿图 ----
        await pg.keyboard.down('w'); await pg.wait_for_timeout(500); await pg.keyboard.up('w')
        await pg.wait_for_function('() => __dao.player.speed < 0.2', timeout=8000)
        rpre = await pg.evaluate(RD)
        await pg.keyboard.press('c')
        await pg.wait_for_timeout(700)
        rc = await pg.evaluate(RD)
        chk(rpre['face'] == 'back' and rc['face'] == 'back' and rc['uid'] != rpre['uid'] and ((abs(rc['sx'] - 1.09) < 0.02) or (abs(rc['sx'] - 0.651) < 0.02)),
            'F6 C 切角色：背面朝向下换角色后仍是背面立绘（不回正面站姿图）sx=%.3f face=%s 贴图已换=%s' % (rc['sx'], rc['face'], rc['uid'] != rpre['uid']))
        await pg.keyboard.press('c'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('c'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('c'); await pg.wait_for_timeout(400)

        # ---- F7 切场景：重置为背面 ----
        await pg.keyboard.down('d'); await pg.wait_for_timeout(700); await pg.keyboard.up('d')
        await pg.wait_for_function('() => __dao.player.speed < 0.2', timeout=8000)
        await pg.evaluate("() => __dao.World.setZone('town')")
        await pg.wait_for_timeout(900)
        rz = await pg.evaluate(RD)
        chk(rz['face'] == 'back' and rz['uid'] == backUid, 'F7 切场景：进入新场景立绘重置为背面 face=%s' % rz['face'])

        # ---- 3D 主角：相机相对朝向 ----
        await pg.evaluate("() => { window.__use2D = false; var P = __dao.player; P.x = 0; P.z = 6; P.speed = 0; __dao.look.yaw = Math.PI; __dao.anim.heroYaw = null; __dao.anim.faceRel = null; __dao.anim.moveYaw = null; }")
        await pg.wait_for_timeout(500)
        res = {}
        REL = "() => { var a = __dao.anim.heroYaw, l = __dao.look.yaw; if (a == null) return null; var d = a - l; while (d > Math.PI) d -= 2*Math.PI; while (d < -Math.PI) d += 2*Math.PI; return +d.toFixed(3); }"
        WANT = {'w': 0.0, 's': 0.0, 'd': 1.5708, 'a': -1.5708}
        for key, name in [('w', 'W前进'), ('s', 'S后退'), ('d', 'D右横移'), ('a', 'A左横移')]:
            await pg.keyboard.down(key)
            try:
                await pg.wait_for_function('''(tg) => { var a = __dao.anim.heroYaw, l = __dao.look.yaw; if (a == null) return false; var d = a - l; while (d > Math.PI) d -= 2*Math.PI; while (d < -Math.PI) d += 2*Math.PI; return Math.abs(d - tg) < 0.15 && __dao.player.speed > 0.6; }''', arg=WANT[key], timeout=9000)
            except Exception:
                pass
            await pg.wait_for_timeout(200)
            res[key] = await pg.evaluate(REL)
            await pg.keyboard.up(key)
            await pg.wait_for_function('() => __dao.player.speed < 0.2', timeout=10000)
            await pg.wait_for_timeout(300)
            res[key + '_stay'] = await pg.evaluate(REL)
        chk(abs(res['w']) < 0.2 and abs(res['w_stay']) < 0.2, 'F8 3D W 前行：背对镜头前进 Δ=%s /停步 Δ=%s' % (res['w'], res['w_stay']))
        chk(abs(res['s']) < 0.2 and abs(res['s_stay']) < 0.2, 'F9 3D S 后退：不转身，保持背对镜头倒退 Δ=%s /停步 Δ=%s' % (res['s'], res['s_stay']))
        chk(abs(res['d'] - 1.5708) < 0.3 and abs(res['d_stay'] - 1.5708) < 0.3, 'F10 3D D 右移：侧身朝右 Δ=%s /停步保持 Δ=%s' % (res['d'], res['d_stay']))
        chk(abs(res['a'] + 1.5708) < 0.3 and abs(res['a_stay'] + 1.5708) < 0.3, 'F11 3D A 左移：侧身朝左 Δ=%s /停步保持 Δ=%s' % (res['a'], res['a_stay']))

        # ---- F12–F13 停稳后背对 + 转动镜头仍背对（跟随镜头同向转） ----
        await pg.evaluate("() => { var P = __dao.player; P.speed = 0; __dao.look.yaw = Math.PI; __dao.anim.faceRel = 0; __dao.anim.heroYaw = Math.PI; }")
        await pg.wait_for_timeout(600)
        d0 = await pg.evaluate(REL)
        await pg.evaluate("() => { __dao.look.yaw = Math.PI + 1.15; }")
        await pg.wait_for_timeout(2600)
        d1 = await pg.evaluate(REL)
        chk(abs(d0) < 0.2 and abs(d1) < 0.25, 'F12 3D 停稳保持背对 Δ=%s；镜头右转 1.15rad 后仍背对 Δ=%s' % (d0, d1))
        await pg.evaluate("() => { __dao.look.yaw = Math.PI - 2.4; }")
        await pg.wait_for_timeout(2600)
        d2 = await pg.evaluate(REL)
        chk(abs(d2) < 0.25, 'F13 3D 镜头再反向猛转 -2.4rad 后仍背对 Δ=%s' % d2)

        await pg.evaluate("() => { window.__use2D = true; }")
        await pg.wait_for_timeout(400)

        chk(len(errs) == 0, 'G 页面报错 0 (%d) %s' % (len(errs), errs[:2]))
        await b.close()

    print('  PASS %d / FAIL %d' % (len(ok), len(bad)))
    for x in ok:
        print('  ok  ', x)
    for x in bad:
        print('  FAIL', x)
    line = 'F46|n=%d|pass=%d|fail=%d|fail_gates=%s|%s' % (len(ok) + len(bad), len(ok), len(bad), json.dumps(bad, ensure_ascii=False) if bad else '[]', 'PASS' if not bad else 'FAIL')
    print(line)
    io.open(os.path.join(W, '判据_朝向_v48.txt'), 'w', encoding='utf-8').write('\n'.join(ok + ['FAIL: ' + x for x in bad]) + '\n' + line + '\n')
    return 0 if not bad else 2

asyncio.run(main())
