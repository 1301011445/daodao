# -*- coding: utf-8 -*-
# v3.7 自检：01 v1.7 全域丧尸交互（城镇/高楼大厦 连斩·定身符·星火）+ 仙缘三枚落地
#          03 丧尸扑抓骤停（前摇 0.5s → 前扑 0.22s / 7.5m/s 抓 8 点 → 骤停 0.6s → CD 3.5–5s）
import asyncio, os
from playwright.async_api import async_playwright

D = '/home/user/Doubao/chats/38460479976583170/道副本游戏'

HELPERS = r'''
window.__t38 = {
  live: function(idx){ return __dao.Life.zombies(idx); },
  put: function(x, z){ __dao.player.x = x; __dao.player.z = z; },
  step: function(dt, n, t, idx){ for (var i = 0; i < n; i++){ t += dt; __dao.Life.update(dt, t, idx); } return t; },
  resetP: function(hp){
    var P = __dao.pstat; P.dead = false; P.inv = 0; P.regenT = 0; P.shieldT = 0; P.blessT = 0; P.hp = (hp == null ? 100 : hp);
    try { __dao.Life.shieldBreak(); __dao.Life.blessBreak(); } catch(e){}
  }
};
'''


async def main():
    ok = []; bad = []
    def chk(cond, tag):
        (ok if cond else bad).append(tag)

    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium',
            args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1000, 'height': 760})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.goto('file://' + os.path.join(D, '万象世界_v44.html'), timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.Life && window.__dao.Life.cfg && window.__dao.monsters.length >= 5', timeout=90000)
        await pg.wait_for_timeout(1200)
        await pg.evaluate(HELPERS)

        # ---------- A. 配置 / 接线 ----------
        cfg = await pg.evaluate('() => __dao.Life.cfg')
        bu = cfg.get('blessUse') or {}
        chk(bu.get('need') == 3 and bu.get('heal') == 20 and bu.get('shDur') == 2.5, 'A1 PV.blessUse 3枚/+20/护体2.5s %s' % bu)
        zc = cfg.get('zombieGrab') or {}
        chk(zc.get('range') == 2.6 and zc.get('pre') == 0.5 and zc.get('lunge') == 0.22 and zc.get('speed') == 7.5 and zc.get('hitR') == 0.95
            and zc.get('dmg') == 8 and zc.get('stun') == 0.6 and zc.get('cdMin') == 3.5 and zc.get('cdMax') == 5.0,
            'A2 PV.zombieGrab 2.6m/0.5s/0.22s/7.5/0.95/8/0.6s/3.5–5s %s' % zc)
        hud = await pg.evaluate("() => ({ chip: !!document.getElementById('blessChip'), txt: (document.getElementById('blessChip')||{}).textContent || '' })")
        chk(hud['chip'] and hud['txt'] == '仙缘 0/3', 'A3 HUD 仙缘 chip 存在 初始「%s」' % hud['txt'])
        exp = await pg.evaluate("() => ({ bless: typeof __dao.Life.bless, grab: typeof __dao.Life.grab, bb: typeof __dao.Life.blessBreak })")
        chk(exp['bless'] == 'function' and exp['grab'] == 'object' and exp['bb'] == 'function', 'A4 Life.bless/grab/blessBreak 已暴露 %s' % exp)

        # ---------- B. 仙人赐福 → 仙缘（山野 idx 1）----------
        r = await pg.evaluate('''() => {
            var li = __t38.live(1), im = li.filter(function(o){ return o.k === 'immortal'; })[0];
            var P = __dao.pstat; __t38.resetP(50);
            P.bless = 0; P.blessUsed = 0;
            var t = 2000; t = __t38.step(0.05, 2, t, 1);
            var rOld = im.r; im.r = 0;
            im.pv.armed = true; im.pv.rearmR = 2.6; im.pv.n = 0;
            var bp = im.rig.root.position;
            var out = { steps: [] };
            for (var k = 0; k < 3; k++){
                __t38.put(bp.x + 1.5, bp.z);
                t = __t38.step(0.05, 4, t, 1);
                out.steps.push({ k: k + 1, bless: P.bless, used: P.blessUsed, hp: P.hp, t: +(P.blessT || 0).toFixed(2),
                                 chip: document.getElementById('blessChip').textContent, hpChip: document.getElementById('hpChip').textContent,
                                 bubble: document.getElementById('bubble').textContent, ring: __dao.Life.fx().filter(function(q){ return q.kind === 'bring'; }).length,
                                 bvis: __dao.Life.bless().visible });
                __t38.put(bp.x + 6.0, bp.z);
                t = __t38.step(0.05, 4, t, 1);     // 离开 2.6m 重新武装
            }
            out.visDuring = __dao.Life.bless().visible;
            // 金辉挡一击：先等 inv 清 0
            P.inv = 0; var hp0 = P.hp;
            __dao.hurt(30);
            out.hit1 = { hp: P.hp, hp0: hp0, blessT: P.blessT, inv: +P.inv.toFixed(2), bubble: document.getElementById('bubble').textContent, vis: __dao.Life.bless().visible };
            t = __t38.step(0.05, 20, t, 1);        // 等 inv 0.6s 过
            P.inv = 0;
            __dao.hurt(10);
            out.hit2 = { hp: P.hp, inv: +P.inv.toFixed(2) };
            // 回血封顶：hp 95 + 第 3 枚 → 只回 5
            P.hp = 95; P.bless = 2; P.blessUsed = P.blessUsed;
            im.pv.armed = true;
            __t38.put(bp.x + 1.5, bp.z);
            t = __t38.step(0.05, 4, t, 1);
            out.cap = { hp: P.hp, bless: P.bless, used: P.blessUsed, bubble: document.getElementById('bubble').textContent };
            im.r = rOld;
            return out;
        }''')
        s1, s2, s3 = r['steps']
        chk(s1['bless'] == 1 and s1['used'] == 0 and s1['hp'] == 50 and s1['t'] == 0 and s1['chip'] == '仙缘 1/3', 'B1 第 1 枚：计数 +1 不回血 chip=%s hp=%s' % (s1['chip'], s1['hp']))
        chk(s2['bless'] == 2 and s2['used'] == 0 and s2['hp'] == 50 and s2['chip'] == '仙缘 2/3', 'B2 第 2 枚：计数 2 不回血 chip=%s hp=%s' % (s2['chip'], s2['hp']))
        chk(s3['bless'] == 0 and s3['used'] == 1 and s3['hp'] == 70, 'B3 第 3 枚凝仙缘：计数清零/used=1/气血 50→70 (%s/%s/%s)' % (s3['bless'], s3['used'], s3['hp']))
        chk(2.0 <= s3['t'] <= 2.5 and s3['bvis'] is True and s3['ring'] >= 1, 'B4 护体 2.5s 计时 %.2fs / 金壳可见 %s / 金环 %d' % (s3['t'], s3['bvis'], s3['ring']))
        chk('仙缘' in s3['bubble'] and '+20' in s3['bubble'] and '金辉护体' in s3['bubble'] and s3['chip'] == '仙缘 0/3' and s3['hpChip'] == '气血 70',
            'B5 气泡/气血 chip 文案 [%s] chip=%s hp=%s' % (s3['bubble'][:30], s3['chip'], s3['hpChip']))
        h1 = r['hit1']
        chk(h1['hp'] == h1['hp0'] and h1['blessT'] == 0 and h1['vis'] is False and '仙缘金辉' in h1['bubble'],
            'B6 金辉护体挡下一击 hp=%s→%s blessT=%s vis=%s [%s]' % (h1['hp0'], h1['hp'], h1['blessT'], h1['vis'], h1['bubble']))
        chk(r['hit2']['hp'] == 60, 'B7 护体破后正常受伤 70→%s' % r['hit2']['hp'])
        chk(r['cap']['hp'] == 100 and '仙缘' in r['cap']['bubble'] and '+5' in r['cap']['bubble'],
            'B8 回血封顶 hp=%s 气泡含 +5 [%s]' % (r['cap']['hp'], r['cap']['bubble'][:36]))

        # ---------- C. 城镇街道丧尸：定身符直接镇住（idx 7）----------
        await pg.evaluate("() => { __dao.setZone('town'); }")
        await pg.wait_for_function("() => !!(__dao.World.info(7) && __dao.World.info(7).root)", timeout=120000)
        await pg.wait_for_timeout(800)
        r = await pg.evaluate('''() => {
            __t38.resetP(100);
            var zs = __t38.live(7).filter(function(z){ return z.k === 'zombie'; });
            var z = zs[0];
            z.st = 'walk'; z.zt = 0; z.zaCD = 99; z.rig.root.position.set(z.x, 0, z.z);
            __t38.put(z.x, z.z + 4.2);
            __dao.Skills.st.seal = 0;
            var cast = __dao.Skills.cast('seal');
            var a = { cast: cast, st: z.st, zt: z.zt, bubble: document.getElementById('bubble').textContent, ring: !!z.ring, sd: __dao.Skills.cd('seal') };
            var again = __dao.Life.hurtZ(z, 'seal');
            var t = 300; t = __t38.step(0.05, 80, t, 7);      // 4s 后仍镇住
            var b = { st: z.st, again: again, rx: +z.rig.root.rotation.x.toFixed(2) };
            // 镇住的丧尸不吃连斩
            __t38.put(z.x, z.z + 1.2); __dao.look.yaw = Math.PI;
            __dao.strike();
            var c = { st: z.st };
            return { n: zs.length, a: a, b: b, c: c };
        }''')
        chk(r['n'] == 1, 'C0 城镇街道丧尸 1 只在位')
        chk(r['a']['cast'] is True and r['a']['st'] == 'stopped' and r['a']['zt'] == 0 and r['a']['ring'] is True and r['a']['sd'] == 12,
            'C1 城镇丧尸被定身符直接镇住 st=%s cast=%s 金环=%s cd=%s' % (r['a']['st'], r['a']['cast'], r['a']['ring'], r['a']['sd']))
        chk('镇住' in r['a']['bubble'] and '起不来' in r['a']['bubble'], 'C2 气泡文案 [%s]' % r['a']['bubble'][:30])
        chk(r['b']['st'] == 'stopped' and r['b']['again'] is False and r['b']['rx'] < -1.3, 'C3 4s 后仍镇住不再起 st=%s again=%s rx=%.2f' % (r['b']['st'], r['b']['again'], r['b']['rx']))
        chk(r['c']['st'] == 'stopped', 'C4 已镇住的丧尸再挨连斩不倒 C4=%s' % r['c']['st'])

        # ---------- D. 高楼大厦丧尸：连斩砍倒 + 星火倒地/镇住（idx 9）----------
        await pg.evaluate("() => { __dao.setZone('city'); }")
        await pg.wait_for_function("() => !!(__dao.World.info(9) && __dao.World.info(9).root)", timeout=120000)
        await pg.wait_for_timeout(800)
        r = await pg.evaluate('''() => {
            __t38.resetP(100);
            var zs = __t38.live(9).filter(function(z){ return z.k === 'zombie'; });
            var z0 = zs[0], z1 = zs[1];
            [z0, z1].forEach(function(z){ z.st = 'walk'; z.zt = 0; z.zaCD = 99; z.rig.root.position.set(z.x, 0, z.z); });
            // D1 连斩砍倒（城市场景，不看 isRain）
            __t38.put(z0.x, z0.z + 1.2); __dao.look.yaw = Math.PI;
            __dao.strike();
            var a = { st: z0.st, zt: z0.zt, bubble: document.getElementById('bubble').textContent };
            // D2 星火命中行走丧尸 → 倒地
            __t38.put(z1.x, z1.z + 3.0); __dao.look.yaw = Math.PI;
            __dao.Skills.st.star = 0;
            var cast = __dao.Skills.cast('star');
            var t = 400;
            for (var i = 0; i < 24 && z1.st === 'walk'; i++){ t += 0.05; __dao.Skills.tick(0.05, t); __dao.Life.update(0.05, t, 9); }
            var b = { cast: cast, st: z1.st, proj: __dao.Skills.projs.length, bubble: document.getElementById('bubble').textContent };
            // D3 倒地的星火再中 → 镇住
            var h = __dao.Life.hurtZ(z1, 'star');
            t = __t38.step(0.05, 40, t, 9);
            var c = { st: z1.st, h: h };
            return { n: zs.length, a: a, b: b, c: c };
        }''')
        chk(r['n'] == 2, 'D0 高楼大厦丧尸 2 只在位')
        chk(r['a']['st'] == 'down' and r['a']['zt'] == 0, 'D1 大厦丧尸挨连斩倒地 st=%s' % r['a']['st'])
        chk(r['b']['cast'] is True and r['b']['st'] == 'down', 'D2 大厦丧尸被星火命中倒地 st=%s cast=%s' % (r['b']['st'], r['b']['cast']))
        chk('星火' in r['b']['bubble'] and '倒地三息' in r['b']['bubble'], 'D2b 星火命中丧尸气泡 [%s]' % r['b']['bubble'][:28])
        chk(r['c']['h'] is True and r['c']['st'] == 'stopped', 'D3 倒地再中星火 → 镇住不起 st=%s' % r['c']['st'])

        # ---------- E. 丧尸扑抓骤停（idx 9，用 z0）----------
        r = await pg.evaluate('''() => {
            __t38.resetP(100);
            var zs = __t38.live(9).filter(function(z){ return z.k === 'zombie'; });
            var z = zs[0];
            function fresh(px, pz){
                z.st = 'walk'; z.zt = 0; z.zaCD = 0; z.zaHit = false; z.attacks = 0; z.grabs = 0; z.pres = 0;
                z.rig.root.rotation.x = 0; z.rig.root.position.set(z.x, 0, z.z);
                __t38.put(px, pz); __dao.look.yaw = Math.PI;
                __t38.resetP(100);
            }
            var t = 500;
            // E1 触发前摇：1.8m 内、CD 到点 → 首帧进 pre
            fresh(z.x, z.z + 1.8);
            t = __t38.step(0.05, 1, t, 9);
            var pre0 = { st: z.st, pres: z.pres, hp: __dao.pstat.hp };
            t = __t38.step(0.05, 5, t, 9);                    // 累计 0.30s，仍在 pre
            var pre3 = { st: z.st, rx: +z.rig.root.rotation.x.toFixed(2), armL: +z.rig.armL.rotation.x.toFixed(2), armR: +z.rig.armR.rotation.x.toFixed(2), hp: __dao.pstat.hp, zt: +z.zt.toFixed(2) };
            // 走完前摇 → lunge
            var guard = 0; while (z.st === 'pre' && guard++ < 10){ t = __t38.step(0.05, 1, t, 9); }
            var lg0 = { st: z.st, attacks: z.attacks, zt: +z.zt.toFixed(2), x: z.rig.root.position.x, z: z.rig.root.position.z, hp: __dao.pstat.hp };
            if (z.st === 'lunge') t = __t38.step(0.05, 1, t, 9);
            var lg1 = { st: z.st, rx: +z.rig.root.rotation.x.toFixed(2), armL: +z.rig.armL.rotation.x.toFixed(2) };
            // lunge 内采样直到 stun
            guard = 0; while (z.st === 'lunge' && guard++ < 10){ t = __t38.step(0.05, 1, t, 9); }
            var st0 = { inv: +__dao.pstat.inv.toFixed(2), sh: __dao.pstat.shieldT, bl: __dao.pstat.blessT, dead: __dao.pstat.dead, zt0: +z.zt.toFixed(2), st: z.st, zt: +z.zt.toFixed(2), x: z.rig.root.position.x, z: z.rig.root.position.z, hp: __dao.pstat.hp, grabs: z.grabs, rx: +z.rig.root.rotation.x.toFixed(2), armL: +z.rig.armL.rotation.x.toFixed(2) };
            var gx = z.rig.root.position.x, gz = z.rig.root.position.z;
            t = __t38.step(0.05, 3, t, 9);                    // 骤停 0.20s：不再前冲
            var st1 = { st: z.st, moved: Math.hypot(z.rig.root.position.x - gx, z.rig.root.position.z - gz), rx: +z.rig.root.rotation.x.toFixed(2), hp: __dao.pstat.hp };
            guard = 0; while (z.st === 'stun' && guard++ < 20){ t = __t38.step(0.05, 1, t, 9); }
            var backW = { st: z.st, rx: +z.rig.root.rotation.x.toFixed(3), ry: +z.rig.root.position.y.toFixed(3), cd: +z.zaCD.toFixed(2) };

            // E2 闪避：前摇里挪开 4m → 扑空
            fresh(z.x, z.z + 1.8);
            t = __t38.step(0.05, 2, t, 9);                    // 进入 pre
            var dodgePre = { st: z.st };
            __t38.put(z.x + 4.0, z.z + 1.8);
            guard = 0; while (z.st !== 'walk' && guard++ < 40){ t = __t38.step(0.05, 1, t, 9); }
            var dodge = { st: z.st, hp: __dao.pstat.hp, grabs: z.grabs, attacks: z.attacks };

            // E3 扑抓前摇中被打断 → 倒地
            fresh(z.x, z.z + 1.8);
            t = __t38.step(0.05, 2, t, 9);
            var preSt = z.st;
            var hit = __dao.Life.hurtZ(z, 'hit');
            var intr = { preSt: preSt, hit: hit, st: z.st, zt: z.zt };
            return { pre0: pre0, pre3: pre3, lg0: lg0, lg1: lg1, st0: st0, st1: st1, backW: backW, dodgePre: dodgePre, dodge: dodge, intr: intr };
        }''')
        chk(r['pre0']['st'] == 'pre' and r['pre0']['pres'] == 1 and r['pre0']['hp'] == 100, 'E1 玩家进 2.6m/CD 到点 → 进前摇 pre=%s pres=%s hp=%s' % (r['pre0']['st'], r['pre0']['pres'], r['pre0']['hp']))
        chk(r['pre3']['st'] == 'pre' and r['pre3']['rx'] <= -0.15 and r['pre3']['armL'] <= -2.0 and r['pre3']['armR'] <= -1.9 and r['pre3']['hp'] == 100,
            'E2 前摇 0.30s 仍后仰蓄势 rx=%.2f armL=%.2f armR=%.2f 未伤人' % (r['pre3']['rx'], r['pre3']['armL'], r['pre3']['armR']))
        chk(r['lg0']['st'] == 'lunge' and r['lg0']['attacks'] == 1 and r['lg1']['rx'] > 0.2 and r['lg1']['armL'] < -1.7, 'E3 前摇 0.5s 到点转前扑 lunge attacks=%d rx=%.2f armL=%.2f' % (r['lg0']['attacks'], r['lg1']['rx'], r['lg1']['armL']))
        lunge_dist = ((r['st0']['x'] - r['lg0']['x']) ** 2 + (r['st0']['z'] - r['lg0']['z']) ** 2) ** 0.5
        chk(1.4 <= lunge_dist <= 1.95, 'E4 前扑 0.22s 冲出 %.2fm（7.5m/s ≈1.65–1.88m）' % lunge_dist)
        chk(r['st0']['st'] == 'stun' and r['st0']['hp'] == 92 and r['st0']['grabs'] == 1, 'E5 扑到玩家扣 8 点 hp=%s grabs=%s st=%s' % (r['st0']['hp'], r['st0']['grabs'], r['st0']['st']) + ' dbg=%s' % ({k:r['st0'][k] for k in ('inv','sh','bl','dead')},))
        chk(r['st0']['rx'] >= 0.25, 'E6 扑完骤停前倾 rotation.x=%.2f' % r['st0']['rx'])
        chk(r['st1']['st'] == 'stun' and r['st1']['moved'] < 0.02 and r['st1']['rx'] > 0.2 and r['st1']['hp'] == 92, 'E7 骤停 0.2s 原地定住 位移=%.3f rx=%.2f' % (r['st1']['moved'], r['st1']['rx']))
        chk(r['backW']['st'] == 'walk' and abs(r['backW']['rx']) < 0.01 and r['backW']['ry'] < 0.001 and 3.5 <= r['backW']['cd'] <= 5.0,
            'E8 0.6s 后回走 回正 rx=%.3f cd=%.2fs（3.5–5s）' % (r['backW']['rx'], r['backW']['cd']))
        chk(r['dodgePre']['st'] == 'pre' and r['dodge']['st'] == 'walk' and r['dodge']['hp'] == 100 and r['dodge']['grabs'] == 0 and r['dodge']['attacks'] == 1,
            'E9 前摇里挪开 4m → 扑空 hp=%s grabs=%s' % (r['dodge']['hp'], r['dodge']['grabs']))
        chk(r['intr']['preSt'] == 'pre' and r['intr']['hit'] is True and r['intr']['st'] == 'down', 'E10 前摇中挨打 → 倒地打断 st=%s' % r['intr']['st'])

        # ---------- F. 雨隘回归：定身符/星火/连斩仍工作（idx 0）----------
        await pg.evaluate("() => { __dao.setZone('rain'); }")
        await pg.wait_for_timeout(800)
        r = await pg.evaluate('''() => {
            __t38.resetP(100);
            var zs = __t38.live(0).filter(function(z){ return z.k === 'zombie'; });
            var z = zs[0]; z.st = 'walk'; z.zt = 0; z.zaCD = 99; z.rig.root.position.set(z.x, 0, z.z);
            __t38.put(z.x, z.z + 4.2);
            __dao.Skills.st.seal = 0;
            var cast = __dao.Skills.cast('seal');
            return { n: zs.length, cast: cast, st: z.st };
        }''')
        chk(r['n'] == 2 and r['cast'] is True and r['st'] == 'stopped', 'F1 雨隘 2 只丧尸，定身符仍直接镇住 st=%s' % r['st'])

        # ---------- G. 无报错 ----------
        chk(len(errs) == 0, 'G 页面报错 0 (%d) %s' % (len(errs), errs[:2]))

        await b.close()

    print('  PASS %d / FAIL %d' % (len(ok), len(bad)))
    for x in bad:
        print('  FAIL:', x)
    print('V37TEST|n=%d|pass=%d|fail=%d|%s' % (len(ok) + len(bad), len(ok), len(bad), 'PASS' if not bad else 'FAIL'))
    return 0 if not bad else 2


asyncio.run(main())