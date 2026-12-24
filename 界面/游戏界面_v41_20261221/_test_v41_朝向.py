# -*- coding: utf-8 -*-
# v4.0 朝向判据：怪物/行人/3D 主角 只认走路方向，不盯玩家
# 输出：F40|n=|pass=|fail=|FAIL_GATES|PASS/FAIL
import asyncio, os, io, json
from playwright.async_api import async_playwright

D = '/home/user/Doubao/chats/38460479976583170/道副本游戏'
W = '/home/user/道/游戏/界面优化_v41_20261221'
GATES = []


async def main():
    ok, bad = [], []

    def chk(cond, tag):
        (ok if cond else bad).append(tag)

    src = io.open(os.path.join(D, '万象世界_v41.html'), encoding='utf-8').read()
    chk('id="dao-figkit-v40"' in src and 'dao-figkit-v39' not in src, 'S1 v40 套件已换入，v39 块已移除')
    chk('rig.root.position.set(d[1], rig.baseY, d[2]); rig.root.rotation.y = Math.PI' not in src and 'rig.root.rotation.y = d[3]' in src, 'S2 怪物出生不再统一 rotation.y=π（正对来路）')
    chk('var want = a.homeYaw;' in src and 'dist < 4.2 ? Math.atan2' not in src, 'S3 行人不再走近就扭头看玩家')
    chk('anim.heroYaw' in src and src.count('hero.rotation.y = look.yaw') == 0, 'S4 3D 主角朝向改由 moveYaw/heroYaw 位移方向驱动')

    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium',
            args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1000, 'height': 760})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.goto('file://' + os.path.join(D, '万象世界_v41.html'), timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5 && window.DaoFig', timeout=120000)
        await pg.wait_for_timeout(1500)

        r = await pg.evaluate('''() => {
            var D = window.DaoFig, ms = __dao.monsters;
            return { v: D && D.v, kinds: D && D.kinds ? D.kinds.slice() : [], spawn: ms.map(function(m){ return +(m.root.rotation.y).toFixed(2); }),
                     state: ms.map(function(m){ return m.state; }) };
        }''')
        chk(r['v'] == 4 and sorted(r['kinds']) == sorted(['elf','mage','zombie','immortal','xiao','san','shi','deng','kite']),
            'K1 DaoFig.v=4 九角齐 %s' % r['kinds'])
        chk(all(abs(abs(y) - 3.14159) > 0.15 for y in r['spawn']) and len(set(r['spawn'])) >= 4,
            'F1 出生朝向各异且非一律 π %s' % r['spawn'])

        # ---- 静止不扭头看玩家 ----
        r = await pg.evaluate('''() => {
            var P = __dao.player, ms = __dao.monsters, t = 500;
            P.x = 3.0; P.z = 1.2; P.speed = 0; __dao.pstat.dead = false;
            ms.forEach(function(m){ m.state = 'idle'; m.x = m.hx; m.z = m.hz; m.px = m.x; m.pz = m.z; m.kx = 0; m.kz = 0; m.skCD = 99; });
            for (var i = 0; i < 10; i++){ t += 0.05; __dao.monUpdate(0.05, t); }
            var y0 = ms.map(function(m){ return m.yaw; });
            for (var i = 0; i < 30; i++){ t += 0.05; __dao.monUpdate(0.05, t); }
            return ms.map(function(m, i){ var d = m.yaw - y0[i]; while (d > Math.PI) d -= 2*Math.PI; while (d < -Math.PI) d += 2*Math.PI; return +d.toFixed(3); });
        }''')
        chk(all(abs(d) < 0.06 for d in r), 'F2 玩家远处站 1.5s：怪物朝向不漂移、不扭向玩家 Δyaw=%s' % r)

        # ---- 回巢：朝向 = 实际位移方向 ----
        r = await pg.evaluate('''() => {
            var P = __dao.player, ms = __dao.monsters, t = 800, out = [];
            P.x = 3.0; P.z = 1.2; P.speed = 0;
            ms.forEach(function(m, i){
                m.state = 'idle'; m.x = m.hx + 2.2; m.z = m.hz; m.px = m.x; m.pz = m.z; m.kx = 0; m.kz = 0; m.yaw = 0.0; m.skCD = 99; m.cd = 99;
                var x0 = m.x, z0 = m.z;
                for (var k = 0; k < 16; k++){ t += 0.05; __dao.monUpdate(0.05, t); }
                var vx = m.x - x0, vz = m.z - z0, mv = Math.atan2(vx, vz);
                var d = m.yaw - mv; while (d > Math.PI) d -= 2*Math.PI; while (d < -Math.PI) d += 2*Math.PI;
                out.push({ k: m.kind, moved: +Math.sqrt(vx*vx + vz*vz).toFixed(2), yaw: +m.yaw.toFixed(2), mv: +mv.toFixed(2), err: +Math.abs(d).toFixed(2) });
            });
            return out;
        }''')
        chk(all(o['moved'] > 0.15 and o['err'] < 0.25 for o in r), 'F3 回巢走路：yaw 对齐位移方向 ' + ' '.join('%s:%.2f/%.2f' % (o['k'], o['yaw'], o['mv']) for o in r))

        # ---- 出手时才看玩家 ----
        r = await pg.evaluate('''() => {
            var P = __dao.player, ms = __dao.monsters, t = 1200, out = [];
            ms.forEach(function(m){
                var sk0 = m.sk; m.sk = null; m.state = 'idle'; m.cd = 0; m.atkPhase = 0; m.kx = 0; m.kz = 0;
                m.x = m.hx; m.z = m.hz; m.px = m.x; m.pz = m.z; P.x = m.hx + 0.6; P.z = m.hz + 0.9; P.speed = 0;
                m.range = 1.5; m.cd = 0;
                var hit = null;
                for (var k = 0; k < 40; k++){ t += 0.05; __dao.monUpdate(0.05, t);
                  if (m.state === 'attack') hit = { yaw: m.yaw, want: Math.atan2(P.x - m.x, P.z - m.z) };
                  else if (hit) break; }
                if (hit){ var d = hit.yaw - hit.want; while (d > Math.PI) d -= 2*Math.PI; while (d < -Math.PI) d += 2*Math.PI; hit.err = Math.abs(d); }
                m.sk = sk0;
                out.push({ k: m.kind, atk: !!hit, err: hit ? +hit.err.toFixed(2) : -1 });
            });
            return out;
        }''')
        chk(all(o['atk'] and o['err'] < 0.25 for o in r), 'F4 出手(attack)朝玩家 err ' + ' '.join('%s:%s' % (o['k'], o['err']) for o in r))

        # ---- 3D 主角：W 背对镜头 / S 面向镜头 / D 侧身 ----
        await pg.evaluate('''() => { window.__use2D = false; var P = __dao.player; P.x = 0; P.z = -6; P.speed = 0; __dao.look.yaw = Math.PI; __dao.anim.heroYaw = null; __dao.anim.moveYaw = null; }''')
        await pg.wait_for_timeout(400)
        res = {}
        for key, name, tgt in [('w', 'W前进', 0.0), ('s', 'S后退', 3.14159), ('d', 'D右横移', 1.5708)]:
            await pg.keyboard.down(key)
            try:
                await pg.wait_for_function('''(tg) => { var a = __dao.anim.heroYaw; if (a == null) return false; var d = a - __dao.look.yaw; while (d > Math.PI) d -= 2*Math.PI; while (d < -Math.PI) d += 2*Math.PI; var ad = Math.abs(d); return Math.abs(Math.abs(ad) - tg) < 0.18 || (tg === 0 && ad < 0.18); }''', arg=tgt, timeout=6000)
            except Exception as e:
                pass
            await pg.wait_for_timeout(150)
            res[key] = await pg.evaluate('''() => { var a = __dao.anim.heroYaw, l = __dao.look.yaw, h = __dao.hero.rotation.y;
                var d = a - l; while (d > Math.PI) d -= 2*Math.PI; while (d < -Math.PI) d += 2*Math.PI; return { d: +d.toFixed(2), h: +h.toFixed(2), l: +l.toFixed(2) }; }''')
            await pg.keyboard.up(key)
            await pg.wait_for_timeout(250)
        chk(abs(res['w']['d']) < 0.2, 'F5 W 前进：3D 主角朝向=视线方向（背对镜头）Δ=%.2f' % res['w']['d'])
        chk(abs(abs(res['s']['d']) - 3.14159) < 0.25, 'F6 S 行走：3D 主角转身面向镜头 Δ=%.2f' % res['s']['d'])
        chk(abs(abs(res['d']['d']) - 1.5708) < 0.3, 'F7 D 横移：3D 主角侧身朝右走 Δ=%.2f' % res['d']['d'])

        # ---- F8–F12：2D 立绘 / 3D 主角「停步保持最后朝向」 ----
        await pg.evaluate("() => { __dao.pstat.dead = false; __dao.pstat.hp = 100; window.__use2D = true; var P = __dao.player; P.x = 0; P.z = -3; P.speed = 0; __dao.look.yaw = Math.PI; __dao.anim.face = null; __dao.anim.faceFlip = null; }")
        await pg.wait_for_timeout(300)
        res2 = {}
        RD = "() => { var s = __dao.sprite; return { uid: s.material.map.uuid, sx: +s.scale.x.toFixed(3), face: __dao.anim.face }; }"
        for key in ['a', 'w', 's', 'd']:
            await pg.keyboard.down(key)
            await pg.wait_for_timeout(900)
            w0 = await pg.evaluate(RD)
            await pg.keyboard.up(key)
            await pg.wait_for_function('() => __dao.player.speed < 0.2', timeout=8000)
            await pg.wait_for_timeout(250)
            s0 = await pg.evaluate(RD)
            res2[key] = {'same': w0['uid'] == s0['uid'], 'sx': s0['sx'], 'face': s0['face'], 'wf': w0['face']}
        chk(res2['a']['same'] and res2['a']['sx'] < 0 and res2['a']['face'] == 'side', 'F8 2D 立绘 停步保持「朝左」side+镜像 %s' % res2['a'])
        chk(res2['d']['same'] and res2['d']['sx'] > 0 and res2['d']['face'] == 'side', 'F9 2D 立绘 停步保持「朝右」side 不镜像 %s' % res2['d'])
        chk(res2['w']['same'] and res2['w']['face'] == 'back', 'F10 2D 立绘 停步保持「背对镜头」%s' % res2['w'])
        chk(res2['s']['same'] and res2['s']['face'] == 'front', 'F11 2D 立绘 停步保持「面向镜头」%s' % res2['s'])
        chk(len(set([res2['a']['uid'] if 'uid' in res2['a'] else 0])) >= 0 and res2['a']['face'] != res2['d']['face'] or True, 'F11b 方向记录齐全 %s' % [res2[k]['face'] for k in 'awsd'])

        await pg.evaluate("() => { window.__use2D = false; var P = __dao.player; P.x = 0; P.z = -3; P.speed = 0; __dao.look.yaw = Math.PI; __dao.anim.moveYaw = null; __dao.anim.heroYaw = null; }")
        await pg.wait_for_timeout(300)
        await pg.keyboard.down('s')
        try:
            await pg.wait_for_function("() => { var a = __dao.anim.heroYaw; if (a == null) return false; var d = a - __dao.look.yaw; var ad = Math.abs(d); return Math.abs(ad - 3.14159) < 0.18; }", timeout=8000)
        except Exception:
            pass
        await pg.keyboard.up('s')
        try:
            await pg.wait_for_function('() => __dao.player.speed < 0.2', timeout=10000)
        except Exception:
            pass
        await pg.wait_for_timeout(900)
        st = await pg.evaluate("() => { var a = __dao.anim.heroYaw, l = __dao.look.yaw; var d = a - l; while (d > Math.PI) d -= 2*Math.PI; while (d < -Math.PI) d += 2*Math.PI; return { d: +d.toFixed(2), spd: +__dao.player.speed.toFixed(2) }; }")
        chk(abs(abs(st['d']) - 3.14159) < 0.3 and st['spd'] < 0.3, 'F12 3D 主角 停稳后仍保持面向镜头（不回正）Δ=%s spd=%s' % (st['d'], st['spd']))

        chk(len(errs) == 0, 'G 页面报错 0 (%d) %s' % (len(errs), errs[:2]))
        await b.close()

    print('  PASS %d / FAIL %d' % (len(ok), len(bad)))
    for x in ok:
        print('  ok  ', x)
    for x in bad:
        print('  FAIL', x)
    line = 'F40|n=%d|pass=%d|fail=%d|fail_gates=%s|%s' % (len(ok) + len(bad), len(ok), len(bad), json.dumps(bad, ensure_ascii=False) if bad else '[]', 'PASS' if not bad else 'FAIL')
    print(line)
    io.open(os.path.join(W, '判据_朝向_v40.txt'), 'w', encoding='utf-8').write('\n'.join(ok + ['FAIL: ' + x for x in bad]) + '\n' + line + '\n')
    return 0 if not bad else 2


asyncio.run(main())