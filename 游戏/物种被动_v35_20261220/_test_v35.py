# -*- coding: utf-8 -*-
# v3.5 物种被动 v1.5 自检：精灵治愈光环 / 魔法师护盾 / 仙人赐福 / 龙吐息 / 鹿兔受惊逃跑 + 丧尸回归
import asyncio, os
from playwright.async_api import async_playwright

D = '/home/user/Doubao/chats/38460479976583170/道副本游戏'

HELPERS = r'''
window.__t35 = {
  live: function(idx){ return __dao.Life.zombies(idx); },
  put: function(x, z){ __dao.player.x = x; __dao.player.z = z; },
  step: function(dt, n, t, idx){ for (var i = 0; i < n; i++){ t += dt; __dao.Life.update(dt, t, idx); } return t; }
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
        await pg.goto('file://' + os.path.join(D, '万象世界_v35.html'), timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.Life && window.__dao.Life.cfg && window.__dao.monsters.length >= 5', timeout=90000)
        await pg.wait_for_timeout(1200)
        await pg.evaluate(HELPERS)

        # ---------- A. 配置 / 接线 ----------
        cfg = await pg.evaluate('() => __dao.Life.cfg')
        chk(cfg['elf']['healR'] == 3 and cfg['elf']['healPer'] == 1, 'A1 精灵 cfg 3m/每秒+1 %s' % cfg['elf'])
        chk(cfg['mage']['shieldR'] == 5 and cfg['mage']['shieldDur'] == 2 and cfg['mage']['shieldCD'] == 20, 'A2 魔法师 cfg 5m/2s/20s %s' % cfg['mage'])
        chk(cfg['immortal']['blessR'] == 2 and cfg['immortal']['blessRearm'] >= 2.0, 'A3 仙人 cfg 2m 赐福 %s' % cfg['immortal'])
        chk(cfg['dragon']['breathCD'] == 6 and cfg['dragon']['breathDur'] == 1.6, 'A4 龙 cfg 6s/1.6s %s' % cfg['dragon'])
        chk(cfg['deer']['fleeR'] == 2.5 and cfg['deer']['fleeDist'] == 3 and cfg['deer']['returnAt'] == 3, 'A5 鹿 cfg 2.5m/3m/3s %s' % cfg['deer'])
        chk(cfg['rabbit']['fleeR'] == 2.5 and cfg['rabbit']['fleeDist'] == 3 and cfg['rabbit']['returnAt'] == 3, 'A6 兔 cfg 2.5m/3m/3s %s' % cfg['rabbit'])
        cnt = await pg.evaluate('''() => { var out=[]; for (var z=0; z<=10; z++){ __dao.Life.update(0.01, 90 + z * 0.01, z); out.push(__dao.Life.passives(z).length); } return out; }''')
        exp = [0, 4, 4, 3, 2, 2, 4, 2, 3, 1, 3]
        chk(cnt == exp, 'A7 各场景被动实例数 %s (期望 %s)' % (cnt, exp))
        chk(sum(cnt) == 28, 'A8 被动实例合计 28 = %d' % sum(cnt))

        # ---------- B. 精灵 · 治愈光环 ----------
        r = await pg.evaluate('''() => {
            var li = __t35.live(1), e = li.filter(function(o){ return o.k === 'elf'; })[0];
            var P = __dao.pstat; P.dead = false; P.inv = 0; P.regenT = 0; P.shieldT = 0;
            var t = 200; t = __t35.step(0.01, 1, t, 1);
            P.max = 100; P.hp = 50;
            __t35.put(e.x + 0.6, e.z);                       // 精灵原地打转半径 0.9，距玩家恒 <3m
            t = __t35.step(0.05, 40, t, 1);                  // 2.0s
            var near = { hp: P.hp, chip: document.getElementById('hpChip').textContent, on: e.pv.on, ringOp: e.pv.ring.material.opacity };
            P.hp = 50; P.regenT = 0;
            __t35.put(e.x + 12, e.z);                        // 远处
            t = __t35.step(0.05, 40, t, 1);
            var far = { hp: P.hp, on: e.pv.on, ringOp: e.pv.ring.material.opacity };
            P.hp = 99.6; __t35.put(e.x + 0.6, e.z);
            t = __t35.step(0.05, 40, t, 1);
            var capHp = P.hp;
            P.hp = 40; P.dead = true; __t35.put(e.x + 0.6, e.z);
            t = __t35.step(0.05, 20, t, 1);
            var deadHp = P.hp; P.dead = false;
            return { near: near, far: far, capHp: capHp, deadHp: deadHp };
        }''')
        chk(51.9 <= r['near']['hp'] <= 52.1, 'B1 精灵 3m 内 2s 回血 +2 → hp=%.3f' % r['near']['hp'])
        chk(r['near']['chip'] == '气血 ' + str(int(round(r['near']['hp']))), 'B2 HUD 气血同步 → %s' % r['near']['chip'])
        chk(r['near']['on'] > 0.9 and r['near']['ringOp'] > 0.55, 'B3 淡青圈点亮 on=%.2f op=%.2f' % (r['near']['on'], r['near']['ringOp']))
        chk(r['far']['hp'] == 50, 'B4 3m 外不回血 hp=%.3f' % r['far']['hp'])
        chk(r['far']['on'] < 0.1 and r['far']['ringOp'] < 0.32, 'B5 出圈淡青圈转暗 on=%.2f op=%.2f' % (r['far']['on'], r['far']['ringOp']))
        chk(r['capHp'] == 100, 'B6 回血不超上限 hp=%.3f' % r['capHp'])
        chk(r['deadHp'] == 40, 'B7 倒地时不回血 hp=%.1f' % r['deadHp'])

        # ---------- C. 魔法师 · 护盾 ----------
        r = await pg.evaluate('''() => {
            var li = __t35.live(3), m = li.filter(function(o){ return o.k === 'mage'; })[0];
            var P = __dao.pstat; P.dead = false; P.inv = 0; P.regenT = 0; P.shieldT = 0; P.hp = 100;
            var t = 300; t = __t35.step(0.01, 1, t, 3);
            m.pv.cd = 0; m.pv.casts = 0; m.pv.flash = 0;
            __t35.put(m.x + 0.5, m.z);
            t = __t35.step(0.05, 2, t, 3);                   // 0.1s
            var cast = { shieldT: P.shieldT, cd: m.pv.cd, casts: m.pv.casts, flash: m.pv.flash, sh: __dao.Life.shield(), bubble: document.getElementById('bubble').textContent };
            var hp0 = P.hp; __dao.hurt(30);
            var hit = { hp0: hp0, hp: P.hp, shieldT: P.shieldT, sh: __dao.Life.shield() };
            t = __t35.step(0.05, 40, t, 3);                  // 再 2s，仍在 CD
            var cdNo = { casts: m.pv.casts, cd: m.pv.cd, shieldT: P.shieldT };
            var guard = 0;
            while (m.pv.casts < 2 && guard < 520){ t = __t35.step(0.05, 1, t, 3); guard++; }
            var re = { casts: m.pv.casts, cd: m.pv.cd, shieldT: P.shieldT, waited: guard * 0.05 };
            // 护盾跟着玩家走
            var nx = m.x + 1.8, nz = m.z + 1.6; __t35.put(nx, nz); t = __t35.step(0.05, 1, t, 3);
            var follow = __dao.Life.shield();
            // 到期：2.25s 后失效，再挨打就真掉血
            t = __t35.step(0.05, 45, t, 3);
            var expired = { shieldT: P.shieldT, sh: __dao.Life.shield(), hp: P.hp };
            P.inv = 0; __dao.hurt(10);
            var afterExp = P.hp;
            return { cast: cast, hit: hit, cdNo: cdNo, re: re, follow: follow, expired: expired, afterExp: afterExp, nx: nx, nz: nz };
        }''')
        c = r['cast']
        chk(1.8 <= c['shieldT'] <= 2.0, 'C1 靠近 5m 内立刻套盾 shieldT=%.2f' % c['shieldT'])
        chk(abs(c['cd'] - 19.9) < 0.2 and c['casts'] == 1, 'C2 施放后进 20s CD cd=%.2f casts=%d' % (c['cd'], c['casts']))
        chk(c['sh']['visible'] and c['sh']['opacity'] > 0.15, 'C3 淡紫罩可见 op=%.2f' % c['sh']['opacity'])
        chk(c['sh']['color'] == 'c9b0ff', 'C4 罩色淡紫 #%s' % c['sh']['color'])
        chk('护盾' in c['bubble'], 'C5 气泡提示护盾 → %s' % c['bubble'][:24])
        chk(c['flash'] > 0.5, 'C6 魔法师抬手宝珠亮 flash=%.2f' % c['flash'])
        chk(r['hit']['hp'] == r['hit']['hp0'] and r['hit']['shieldT'] == 0 and not r['hit']['sh']['visible'], 'C7 护盾挡下一击 30 伤 hp=%s→%s 盾碎' % (r['hit']['hp0'], r['hit']['hp']))
        chk(r['cdNo']['casts'] == 1 and r['cdNo']['shieldT'] == 0 and r['cdNo']['cd'] > 15, 'C8 CD 中不再给盾 casts=%d cd=%.1f' % (r['cdNo']['casts'], r['cdNo']['cd']))
        chk(r['re']['casts'] == 2 and r['re']['shieldT'] > 1.5 and r['re']['cd'] > 19, 'C9 约 20s 后自动再给盾 waited=%.2fs shieldT=%.2f cd=%.2f' % (r['re']['waited'], r['re']['shieldT'], r['re']['cd']))
        chk(abs(r['follow']['x'] - r['nx']) < 1e-6 and abs(r['follow']['z'] - r['nz']) < 1e-6 and r['follow']['visible'], 'C10 护盾跟随玩家 (%.2f,%.2f)' % (r['follow']['x'], r['follow']['z']))
        chk(r['expired']['shieldT'] == 0 and not r['expired']['sh']['visible'] and r['afterExp'] == 90, 'C11 2s 后盾消失，再挨 10 伤掉血 hp=%s' % r['afterExp'])

        # ---------- D. 仙人 · 赐福 ----------
        r = await pg.evaluate('''() => {
            var li = __t35.live(5), im = li.filter(function(o){ return o.k === 'immortal'; })[0];
            var P = __dao.pstat; P.dead = false; P.inv = 0; P.regenT = 0; P.shieldT = 0; P.hp = 100; P.bless = 0;
            var t = 400; t = __t35.step(0.01, 1, t, 5);
            im.pv.n = 0; im.pv.armed = true;
            var motes = function(){ return __dao.Life.fx().filter(function(p){ return p.kind === 'mote'; }); };
            __t35.put(im.x + 10, im.z);
            t = __t35.step(0.05, 4, t, 5);
            var far = { bless: P.bless, armed: im.pv.armed };
            __t35.put(im.x + 0.4, im.z);                     // 仙人环绕半径 1.5，距玩家恒 <2m
            t = __t35.step(0.05, 2, t, 5);
            var m1 = motes();
            var first = { bless: P.bless, n: im.pv.n, armed: im.pv.armed, moteN: m1.length, y: m1.length ? m1[0].y : -1, bubble: document.getElementById('bubble').textContent };
            t = __t35.step(0.05, 10, t, 5);                  // 停留 0.5s
            var stay = { bless: P.bless, n: im.pv.n, moteN: motes().length };
            var yEarly = motes().length ? motes()[0].y : -1;
            t = __t35.step(0.05, 10, t, 5);                  // 再 0.5s（光点已下落）
            var mm = motes();
            var mid = { y: mm.length ? mm[0].y : -1, n: mm.length };
            t = __t35.step(0.05, 24, t, 5);                  // 再 1.2s（总 >1.5s 生命期）
            var end = { moteN: motes().length };
            __t35.put(im.x + 10, im.z); t = __t35.step(0.05, 4, t, 5);
            var rearm = { armed: im.pv.armed };
            __t35.put(im.x + 0.4, im.z); t = __t35.step(0.05, 2, t, 5);
            var second = { bless: P.bless, n: im.pv.n, bubble: document.getElementById('bubble').textContent };
            return { far: far, first: first, stay: stay, yEarly: yEarly, mid: mid, end: end, rearm: rearm, second: second };
        }''')
        chk(r['far']['bless'] == 0 and r['far']['armed'], 'D1 远处不赐福 bless=0')
        chk(r['first']['bless'] == 1 and r['first']['n'] == 1 and r['first']['armed'] is False, 'D2 靠近 2m 赐福 +1 bless=%s n=%s' % (r['first']['bless'], r['first']['n']))
        chk(r['first']['moteN'] >= 1 and 1.5 < r['first']['y'] <= 1.75, 'D3 小光点生成 y=%.2f n=%d' % (r['first']['y'], r['first']['moteN']))
        chk('赐福' in r['first']['bubble'] and '第 1 枚' in r['first']['bubble'], 'D4 气泡提示第 1 枚 → %s' % r['first']['bubble'][:26])
        chk(r['stay']['bless'] == 0 + 1 and r['stay']['n'] == 1, 'D5 停留不重复计数 bless=%s' % r['stay']['bless'])
        chk(r['mid']['y'] < r['yEarly'] - 0.35 and r['mid']['y'] < 1.05, 'D6 光点下落 %.2f→%.2f' % (r['yEarly'], r['mid']['y']))
        chk(r['end']['moteN'] == 0, 'D7 光点 1.5s 后消散 n=%d' % r['end']['moteN'])
        chk(r['rearm']['armed'] is True, 'D8 离开 2.6m 后重新可触发')
        chk(r['second']['bless'] == 2 and r['second']['n'] == 2 and '第 2 枚' in r['second']['bubble'], 'D9 再次靠近 +1 → 第 2 枚 [%s]' % r['second']['bubble'][:26])

        # ---------- E. 龙 · 吐息（表演性，不伤玩家） ----------
        r = await pg.evaluate('''() => {
            var li = __t35.live(5), dg = li.filter(function(o){ return o.k === 'dragon'; })[0];
            var P = __dao.pstat; P.dead = false; P.inv = 0; P.regenT = 0; P.shieldT = 0; P.hp = 100;
            var t = 500; t = __t35.step(0.01, 1, t, 5);
            dg.pv.breathing = false; dg.pv.breaths = 0; dg.pv.bt = 0; dg.pv.em = 0; dg.pv.cd = 2.0;
            t = __t35.step(0.05, 4, t, 5);                   // 0.2s 还没到
            var pre = { breathing: dg.pv.breathing, breaths: dg.pv.breaths, cd: dg.pv.cd };
            __t35.put(dg.rig.root.position.x, dg.rig.root.position.z);   // 站在龙正下方
            dg.pv.cd = 0.05;
            t = __t35.step(0.05, 2, t, 5);                   // 0.1s → 开始吐息
            var start = { breathing: dg.pv.breathing, breaths: dg.pv.breaths, bt: dg.pv.bt };
            t = __t35.step(0.05, 8, t, 5);                   // 吐息 0.5s
            var fl = __dao.Life.fx().filter(function(p){ return p.kind === 'flame'; });
            var root = dg.rig.root.position;
            var ys = fl.map(function(p){ return p.y; }), ds = fl.map(function(p){ return Math.hypot(p.x - root.x, p.z - root.z); });
            var mid = { n: fl.length, ymin: ys.length ? Math.min.apply(null, ys) : 0, ymax: ys.length ? Math.max.apply(null, ys) : 0, dmax: ds.length ? Math.max.apply(null, ds) : 0, hp: P.hp };
            t = __t35.step(0.05, 32, t, 5);                  // 走完 1.6s 吐息 + 余量
            var end = { breathing: dg.pv.breathing, breaths: dg.pv.breaths, cd: dg.pv.cd, hp: P.hp, n: __dao.Life.fx().filter(function(p){ return p.kind === 'flame'; }).length };
            t = __t35.step(0.05, 26, t, 5);                  // 1.3s 后火粒散尽
            var clean = { n: __dao.Life.fx().filter(function(p){ return p.kind === 'flame'; }).length, hp: P.hp };
            dg.pv.cd = 0.05; t = __t35.step(0.05, 2, t, 5);
            var again = { breaths: dg.pv.breaths, breathing: dg.pv.breathing };
            return { pre: pre, start: start, mid: mid, end: end, clean: clean, again: again };
        }''')
        chk(r['pre']['breathing'] is False and r['pre']['breaths'] == 0 and r['pre']['cd'] > 1.5, 'E1 未到点不吐息 cd=%.2f' % r['pre']['cd'])
        chk(r['start']['breathing'] is True and r['start']['breaths'] == 1 and 1.3 <= r['start']['bt'] <= 1.6, 'E2 到点开口吐息 bt=%.2f' % r['start']['bt'])
        chk(r['mid']['n'] >= 4 and 4.5 < r['mid']['ymin'] <= r['mid']['ymax'] < 8.0, 'E3 火焰粒子从龙口喷出 n=%d y=[%.2f,%.2f]' % (r['mid']['n'], r['mid']['ymin'], r['mid']['ymax']))
        chk(r['mid']['dmax'] > 1.2, 'E4 火焰向外喷出距离 %.2fm' % r['mid']['dmax'])
        chk(r['mid']['hp'] == 100 and r['end']['hp'] == 100, 'E5 吐息不伤玩家 hp=%s/%s' % (r['mid']['hp'], r['end']['hp']))
        chk(r['end']['breathing'] is False and r['end']['cd'] > 5.0 and r['end']['breaths'] == 1, 'E6 1.6s 后停息进 6s CD cd=%.2f' % r['end']['cd'])
        chk(r['clean']['n'] == 0, 'E7 火粒散尽清理 n=%d' % r['clean']['n'])
        chk(r['again']['breaths'] == 2 and r['again']['breathing'] is True, 'E8 CD 到点再次吐息 breaths=%d' % r['again']['breaths'])

        # ---------- F. 鹿 · 受惊逃跑 ----------
        r = await pg.evaluate('''() => {
            var li = __t35.live(1), d = li.filter(function(o){ return o.k === 'deer'; })[0];
            var P = __dao.pstat; P.dead = false; P.inv = 0; P.regenT = 0; P.shieldT = 0; P.hp = 100;
            var rp = d.rig.root.position;
            d.pv.st = 'calm'; d.pv.armed = true; d.pv.t = 0;
            var t = 600; __t35.put(d.x + 12, d.z);
            t = __t35.step(0.05, 2, t, 1);
            var calm = d.pv.st;
            // 靠近到 2.0m
            var sx = rp.x, sz = rp.z;
            __t35.put(sx + 2.0, sz);
            t = __t35.step(0.05, 1, t, 1);
            var trig = { st: d.pv.st, armed: d.pv.armed };
            var maxHop = 0, t2 = t;
            for (var i = 0; i < 12; i++){ t2 = __t35.step(0.05, 1, t2, 1); if (d.rig.root.position.y > maxHop) maxHop = d.rig.root.position.y; }
            var wp = d.rig.root.position;
            var fleed = { st: d.pv.st, dx: wp.x - sx, dz: wp.z - sz, disp: Math.hypot(wp.x - sx, wp.z - sz), yaw: d.rig.root.rotation.y, x: wp.x, z: wp.z };
            var posW = { x: wp.x, z: wp.z };
            t2 = __t35.step(0.05, 28, t2, 1);                // 到 ~2.05s
            var wait1 = { st: d.pv.st, t: d.pv.t, moved: Math.hypot(d.rig.root.position.x - posW.x, d.rig.root.position.z - posW.z) };
            t2 = __t35.step(0.05, 25, t2, 1);                // 过 3s → 开始回位
            var back1 = { st: d.pv.st, t: d.pv.t };
            t2 = __t35.step(0.05, 60, t2, 1);                // 3s 内回位
            var rp2 = d.rig.root.position;
            var home = { st: d.pv.st, distBase: Math.hypot(rp2.x - d.x, rp2.z - d.z), r: d.r, armed: d.pv.armed };
            // 离开 3.2m 后重新武装
            __t35.put(d.x + 12, d.z); t2 = __t35.step(0.05, 4, t2, 1);
            var rearm = { armed: d.pv.armed, st: d.pv.st };
            // 第二次受惊
            var rp3 = d.rig.root.position; __t35.put(rp3.x + 1.5, rp3.z);
            t2 = __t35.step(0.05, 1, t2, 1);
            var second = { st: d.pv.st };
            // 远处 6m 不再受惊（先复位）
            d.pv.st = 'calm'; d.pv.armed = true; d.pv.t = 0;
            var rp4 = d.rig.root.position; __t35.put(rp4.x + 6.0, rp4.z);
            t2 = __t35.step(0.05, 5, t2, 1);
            var farNo = { st: d.pv.st };
            return { calm: calm, trig: trig, fleed: fleed, maxHop: maxHop, wait1: wait1, back1: back1, home: home, rearm: rearm, second: second, farNo: farNo };
        }''')
        chk(r['calm'] == 'calm', 'F1 远处鹿 calm %s' % r['calm'])
        chk(r['trig']['st'] == 'flee' and r['trig']['armed'] is False, 'F2 2m 内受惊开跑 %s' % r['trig'])
        chk(2.85 <= r['fleed']['disp'] <= 3.1, 'F3 跑开 3m → %.2fm' % r['fleed']['disp'])
        chk(r['fleed']['dx'] < -2.8 and r['fleed']['yaw'] < -1.2, 'F4 背对玩家跑 dx=%.2f yaw=%.2f' % (r['fleed']['dx'], r['fleed']['yaw']))
        chk(r['wait1']['st'] == 'wait' and r['wait1']['moved'] < 1e-6, 'F5 跑开后原地警觉不动 st=%s moved=%.4f' % (r['wait1']['st'], r['wait1']['moved']))
        chk(r['back1']['st'] == 'back', 'F6 满 3s 回位 st=%s t=%.2f' % (r['back1']['st'], r['back1']['t']))
        chk(r['home']['st'] == 'calm' and r['home']['distBase'] <= r['home']['r'] * 1.45 + 0.25, 'F7 回到原巡游圈 st=%s 距原点 %.2f ≤ %.2f' % (r['home']['st'], r['home']['distBase'], r['home']['r']*1.45+0.25))
        chk(r['rearm']['armed'] is True and r['second']['st'] == 'flee', 'F8 远离再靠近→再次受惊 armed=%s st=%s' % (r['rearm']['armed'], r['second']['st']))
        chk(r['farNo']['st'] == 'calm', 'F9 6m 外不受惊 st=%s' % r['farNo']['st'])

        # ---------- G. 兔 · 受惊逃跑 ----------
        r = await pg.evaluate('''() => {
            var li = __t35.live(2), rb = li.filter(function(o){ return o.k === 'rabbit'; })[0];
            var P = __dao.pstat; P.dead = false; P.inv = 0; P.regenT = 0; P.shieldT = 0; P.hp = 100;
            var t = 700; t = __t35.step(0.01, 1, t, 2);
            var rp = rb.rig.root.position;
            rb.pv.st = 'calm'; rb.pv.armed = true; rb.pv.t = 0;
            __t35.put(rb.x + 12, rb.z);
            t = __t35.step(0.05, 2, t, 2);
            var calm = rb.pv.st;
            var sx = rp.x, sz = rp.z; __t35.put(sx + 2.0, sz);
            t = __t35.step(0.05, 1, t, 2);
            var trig = { st: rb.pv.st };
            var maxHop = 0, t2 = t;
            for (var i = 0; i < 12; i++){ t2 = __t35.step(0.05, 1, t2, 2); if (rb.rig.root.position.y > maxHop) maxHop = rb.rig.root.position.y; }
            var wp = rb.rig.root.position;
            var fleed = { st: rb.pv.st, dx: wp.x - sx, disp: Math.hypot(wp.x - sx, wp.z - sz) };
            var posW = { x: wp.x, z: wp.z };
            t2 = __t35.step(0.05, 28, t2, 2);
            var wait1 = { st: rb.pv.st, moved: Math.hypot(rb.rig.root.position.x - posW.x, rb.rig.root.position.z - posW.z) };
            t2 = __t35.step(0.05, 25, t2, 2);
            var back1 = { st: rb.pv.st };
            t2 = __t35.step(0.05, 60, t2, 2);
            var rp2 = rb.rig.root.position;
            var home = { st: rb.pv.st, distBase: Math.hypot(rp2.x - rb.x, rp2.z - rb.z), r: rb.r };
            return { calm: calm, trig: trig, fleed: fleed, maxHop: maxHop, wait1: wait1, back1: back1, home: home };
        }''')
        chk(r['calm'] == 'calm' and r['trig']['st'] == 'flee', 'G1 兔 2m 内受惊 %s→%s' % (r['calm'], r['trig']['st']))
        chk(2.85 <= r['fleed']['disp'] <= 3.1 and r['fleed']['dx'] < -2.8, 'G2 兔跑开 3m 背向玩家 %.2fm dx=%.2f' % (r['fleed']['disp'], r['fleed']['dx']))
        chk(r['maxHop'] > 0.05, 'G3 兔逃跑时蹦跳 maxY=%.2f' % r['maxHop'])
        chk(r['wait1']['st'] == 'wait' and r['wait1']['moved'] < 1e-6 and r['back1']['st'] == 'back', 'G4 跑开后警觉→3s 回位 %s/%s' % (r['wait1']['st'], r['back1']['st']))
        chk(r['home']['st'] == 'calm' and r['home']['distBase'] <= r['home']['r'] * 1.45 + 0.25, 'G5 兔回位 st=%s 距原点 %.2f ≤ %.2f' % (r['home']['st'], r['home']['distBase'], r['home']['r']*1.45+0.25))

        # ---------- H. 回归：丧尸倒地复起仍工作 ----------
        r = await pg.evaluate('''() => {
            var zs = __dao.Life.zombies(0).filter(function(z){ return z.k === 'zombie'; });
            var z = zs[0]; z.st = 'walk'; z.zt = 0; z.rig.root.rotation.x = 0; z.rig.root.position.y = 0;
            var t = 800; __dao.Life.update(0.05, t, 0);
            var r = __dao.Life.hurtZ(z, 'hit');
            var t2 = t;
            for (var i = 0; i < 62; i++){ t2 += 0.05; __dao.Life.update(0.05, t2, 0); }
            var st31 = z.st;
            for (var j = 0; j < 20; j++){ t2 += 0.05; __dao.Life.update(0.05, t2, 0); }
            return { r: r, st31: st31, st41: z.st };
        }''')
        chk(r['r'] is True and r['st31'] == 'rise' and r['st41'] == 'walk', 'H1 丧尸倒地→3.1s 撑起→4.1s 行走 %s/%s/%s' % (r['r'], r['st31'], r['st41']))

        chk(len(errs) == 0, 'I 页面报错 0 (%d) %s' % (len(errs), errs[:2]))

        await b.close()

    print('  PASS %d / FAIL %d' % (len(ok), len(bad)))
    for x in bad:
        print('  FAIL:', x)
    print('V35TEST|n=%d|pass=%d|fail=%d|%s' % (len(ok) + len(bad), len(ok), len(bad), 'PASS' if not bad else 'FAIL'))
    return 0 if not bad else 2


asyncio.run(main())