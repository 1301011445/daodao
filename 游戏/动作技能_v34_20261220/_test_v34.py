# -*- coding: utf-8 -*-
# v3.4 动作/技能 v1.4 自检：雨隘五怪前摇技能（01 规划第二节）+ 丧尸倒地复起（定身/火可阻止）
import asyncio, os, json
from playwright.async_api import async_playwright

D = '/home/user/Doubao/chats/38460479976583170/道副本游戏'

HELPERS = r'''
window.__t = {
  scene: function(){ if (!window.__tScene) window.__tScene = __dao.monsters[0].root.parent; return window.__tScene; },
  reset: function(){
    var sc = __t.scene();
    __dao.monsters.forEach(function(x){
      if (!x.root.parent) sc.add(x.root);
      x.dead=false; x.removed=false; x.hp=x.maxHp; x.state='idle'; x.t=0; x.cd=0; x.skCD=0; x.skT=0; x.frozen=0; x.atkPhase=0; x.struck=false;
      x.x=x.hx; x.z=x.hz; x.kx=0; x.kz=0; x.root.visible=true; x.root.position.x=x.hx; x.root.position.z=x.hz;
    });
    __dao.monProjs().length = 0;
    __dao.monBurns().length = 0;
    __dao.pstat.hp = __dao.pstat.max; __dao.pstat.inv = 0; __dao.pstat.dead = false;
    __dao.player.x = 0; __dao.player.z = -5;
  },
  only: function(idx){
    __dao.monsters.forEach(function(x, i){ if (i !== idx){ x.dead = true; x.t = 0; } });
  },
  step: function(dt, n, t){ for (var i=0;i<n;i++){ t += dt; __dao.monUpdate(dt, t); } return t; }
};
'''
# 注：reset/step 在 evaluate 中用闭包 IIFE 也能跑；HELPERS 作为 __t 工具挂 page。

NAMES = {'xiao': '扑咬', 'san': '掷土块', 'shi': '捶地', 'deng': '灯焰', 'kite': '俯冲'}
TELE = {'xiao': 'ring', 'san': 'target', 'shi': 'slam', 'deng': 'cone', 'kite': 'line'}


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
        await pg.goto('file://' + os.path.join(D, '万象世界_v34.html'), timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.MonKit && window.__dao.monsters.length >= 5', timeout=90000)
        await pg.wait_for_timeout(1200)
        await pg.evaluate(HELPERS)

        # A. 五怪 sk 字段（MonKit.make 返回对象 + 实例）
        meta = await pg.evaluate('''() => {
            var out = {};
            __dao.monsters.forEach(function(m){
                out[m.kind] = { name:m.sk.name, pre:m.sk.pre, cd:m.sk.cd, dmg:m.sk.dmg, range:m.sk.range, kind:m.sk.kind, minR:m.sk.minR||0 };
            });
            var mk = __dao.MonKit.make('xiao');
            out._make_sk = !!(mk.sk && mk.sk.name === '扑咬');
            return out;
        }''')
        for k, nm in NAMES.items():
            r = meta.get(k, {})
            chk(r.get('name') == nm, 'A sk name %s=%s' % (k, r.get('name')))
            chk(r.get('pre', 0) >= 0.3, 'A sk pre %s=%.2f (>=0.3)' % (k, r.get('pre', 0)))
        chk(meta.get('_make_sk') is True, 'A MonKit.make 返回 sk')
        chk(abs(meta['xiao']['pre'] - 0.30) < 1e-6 and abs(meta['san']['pre'] - 0.40) < 1e-6 and abs(meta['shi']['pre'] - 0.60) < 1e-6 and abs(meta['deng']['pre'] - 0.50) < 1e-6 and abs(meta['kite']['pre'] - 0.50) < 1e-6,
            'A pre 0.30/0.40/0.60/0.50/0.50')

        # B. 五个技能逐个真跑（前摇可见 + 结算）
        async def run_case(idx, px, pz, pre_steps, total_steps):
            return await pg.evaluate('''(a) => {
                var idx=a[0], px=a[1], pz=a[2];
                __t.reset(); __t.only(idx);
                var m = __dao.monsters[idx];
                __dao.player.x = px; __dao.player.z = pz;
                var hp0 = __dao.pstat.hp, mx0 = m.x, mz0 = m.z;
                var t = 100, log = [];
                __t.step(0.05, 1, t); t += 0.05;
                var first = { state:m.state, tele:!!m.tele, teleKind:m.teleKind||'', hp:__dao.pstat.hp };
                // 走到前摇中途（pre_steps-1 步）
                for (var i=1;i<a[3];i++){ t += 0.05; __dao.monUpdate(0.05, t); }
                var mid = { state:m.state, tele:!!m.tele, hp:__dao.pstat.hp, t:m.skT };
                var guard = 0;
                while (m.state === 'pre' && guard < 40){ t += 0.05; __dao.monUpdate(0.05, t); guard++; }
                var after = { state:m.state, hp:__dao.pstat.hp, tele:!!m.tele, skCD:m.skCD, x:m.x, z:m.z, px:__dao.player.x, pz:__dao.player.z, projs:__dao.monProjs().length, burns:__dao.monBurns().length };
                return { first:first, mid:mid, after:after, hp0:hp0, mx0:mx0, mz0:mz0, pre_steps_taken: a[3] };
            }''', [idx, px, pz, pre_steps, total_steps])

        # B1 雨魈 扑咬：前摇 0.30s / 伤害 9 / 前扑 1.8m
        r = await run_case(0, 1.2, -10.3, 5, 0)
        chk(r['first']['state'] == 'pre' and r['first']['tele'] and r['first']['teleKind'] == 'ring', 'B1 雨魈 前摇起手+预警环 %s' % r['first'])
        chk(r['mid']['state'] == 'pre' and r['mid']['tele'] and r['mid']['hp'] == r['hp0'], 'B1 雨魈 0.25s 仍未伤人(前摇可见) hp=%s' % r['mid']['hp'])
        chk(r['after']['state'] != 'pre' and r['after']['tele'] is False, 'B1 雨魈 前摇结束清预警')
        chk(r['after']['hp'] == r['hp0'] - 9, 'B1 雨魈 扑咬伤害 9 → hp=%s' % r['after']['hp'])
        chk(abs(r['after']['z'] - (r['mz0'] + 1.8)) < 0.25, 'B1 雨魈 前扑 1.8m → z=%.2f' % r['after']['z'])
        chk(r['after']['skCD'] > 3.0, 'B1 雨魈 技能进 CD %.2f' % r['after']['skCD'])

        # B2 伞魅 掷土块：前摇 0.40s / 弹道 / 伤害 5
        r = await run_case(1, -1.7, -14.5, 7, 0)
        chk(r['first']['state'] == 'pre' and r['first']['teleKind'] == 'target', 'B2 伞魅 落点预警 %s' % r['first'])
        chk(r['mid']['state'] == 'pre' and r['mid']['hp'] == r['hp0'], 'B2 伞魅 0.35s 仍未伤人')
        chk(r['after']['state'] != 'pre' and r['after']['projs'] == 1, 'B2 伞魅 前摇后掷出土块 projs=%s' % r['after']['projs'])
        chk(r['after']['hp'] == r['hp0'], 'B2 伞魅 飞行中未伤 hp=%s' % r['after']['hp'])
        r2 = await pg.evaluate('''() => { var hp0=__dao.pstat.hp, t=200; for (var i=0;i<14;i++){ t+=0.05; __dao.monUpdate(0.05, t); } return { hp:__dao.pstat.hp, hp0:hp0, projs:__dao.monProjs().length }; }''')
        chk(r2['hp'] == r2['hp0'] - 5, 'B2 伞魅 土块落地伤害 5 → hp=%s' % r2['hp'])
        chk(r2['projs'] == 0, 'B2 伞魅 土块结束清理 projs=%s' % r2['projs'])

        # B3 石敢当 捶地：前摇 0.60s / 半径 3m / 伤害 12 + 击退 1.5m
        r = await run_case(2, 0.3, -24.9, 9, 0)
        chk(r['first']['state'] == 'pre' and r['first']['teleKind'] == 'slam', 'B3 石敢当 红圈预警 %s' % r['first'])
        chk(r['mid']['state'] == 'pre' and r['mid']['hp'] == r['hp0'], 'B3 石敢当 0.45s 仍未伤人')
        chk(r['after']['hp'] == r['hp0'] - 12, 'B3 石敢当 捶地伤害 12 → hp=%s' % r['after']['hp'])
        moved = abs(r['after']['pz'] - (-24.9))
        chk(moved >= 1.4, 'B3 石敢当 击退位移 %.2f (≥1.5 期望, 含 hurtPlayer 0.5 推)' % moved)
        # 圈外不受伤
        r = await run_case(2, 0.3, -23.8, 9, 0)   # 距 3.4m > 3m 但 < aggro 6.6，且 3.4 < range? range=3 不触发锤地? 用技能条件 dist<range=3 → 不会起手
        chk(r['first']['state'] != 'pre', 'B3 石敢当 3.4m 外不起手（range 3）%s' % r['first']['state'])

        # B4 灯笼魅 灯焰：前摇 0.50s / 扇形 70° / 7 + 灼烧 7×2
        r = await run_case(3, 1.5, -11.7, 7, 0)
        chk(r['first']['state'] == 'pre' and r['first']['teleKind'] == 'cone', 'B4 灯笼魅 扇形预警 %s' % r['first'])
        chk(r['mid']['state'] == 'pre' and r['mid']['hp'] == r['hp0'], 'B4 灯笼魅 0.35s 仍未伤人')
        chk(r['after']['hp'] == r['hp0'] - 7, 'B4 灯笼魅 灯焰直伤 7 → hp=%s' % r['after']['hp'])
        chk(r['after']['burns'] == 2 or r['after']['burns'] == 1, 'B4 灯笼魅 挂上灼烧 burns=%s' % r['after']['burns'])
        r2 = await pg.evaluate('''() => { var seq=[], t=300; for (var i=0;i<24;i++){ t+=0.05; __dao.monUpdate(0.05, t); seq.push(Math.round(__dao.pstat.hp)); } return { seq:seq, burns:__dao.monBurns().length }; }''')
        chk(r2['seq'][-1] == r['hp0'] - 21, 'B4 灯笼魅 灼烧 2 跳共 -14 → hp=%s seq=%s' % (r2['seq'][-1], r2['seq']))
        chk(r2['burns'] == 0, 'B4 灯笼魅 灼烧结束清理')
        # 背后不吃扇形
        r = await run_case(3, 1.5, -20.7, 7, 0)  # 怪在 -16.2，人在 -20.7 距离 4.5 但起手时 aimYaw 朝人 → 一定会中；改测：起手后瞬移人
        # 扇形外：用 evaluate 手动起手后把玩家挪到背后
        back = await pg.evaluate('''() => {
            __t.reset(); __t.only(3);
            var m=__dao.monsters[3]; __dao.player.x=1.5; __dao.player.z=-11.7; var hp0=__dao.pstat.hp, t=100;
            __t.step(0.05, 4, t); t += 0.2;          // 进入 pre 并锁定朝 +z
            __dao.player.x=1.5; __dao.player.z=-20.7;   // 瞬移到背后（同距 4.5m）
            while (m.state==='pre'){ t+=0.05; __dao.monUpdate(0.05, t); }
            return { hp:__dao.pstat.hp, hp0:hp0, burns:__dao.monBurns().length };
        }''')
        chk(back['hp'] == back['hp0'] and back['burns'] == 0, 'B4 灯笼魅 扇形外(背后)不中 hp=%s' % back['hp'])

        # B5 纸鸢煞 俯冲：前摇 0.50s / 直线 6m / 伤害 11
        r = await run_case(4, -1.3, -18.6, 7, 0)
        chk(r['first']['state'] == 'pre' and r['first']['teleKind'] == 'line', 'B5 纸鸢煞 直线预警 %s' % r['first'])
        chk(r['mid']['state'] == 'pre' and r['mid']['hp'] == r['hp0'], 'B5 纸鸢煞 0.35s 仍未伤人')
        chk(r['after']['hp'] == r['hp0'] - 11, 'B5 纸鸢煞 俯冲伤害 11 → hp=%s' % r['after']['hp'])
        chk(abs(r['after']['z'] - (-23.6 + 6.0)) < 0.3, 'B5 纸鸢煞 冲 6m → z=%.2f' % r['after']['z'])
        # 俯冲线外（横向 2m）不中
        out = await pg.evaluate('''() => {
            __t.reset(); __t.only(4);
            var m=__dao.monsters[4]; __dao.player.x=-1.3; __dao.player.z=-18.6; var hp0=__dao.pstat.hp, t=100;
            __t.step(0.05, 4, t); t += 0.2;         // 已锁定朝 +z
            __dao.player.x = m.x + 2.0;             // 横向挪开 2m
            while (m.state==='pre'){ t+=0.05; __dao.monUpdate(0.05, t); }
            return { hp:__dao.pstat.hp, hp0:hp0 };
        }''')
        chk(out['hp'] == out['hp0'], 'B5 纸鸢煞 线外 2m 不中 hp=%s' % out['hp'])

        # C. 丧尸倒地复起
        zinfo = await pg.evaluate('''() => {
            __t.reset();
            var zs = __dao.Life.zombies(0).filter(function(z){ return z.k === 'zombie'; });
            return { n: zs.length, st: zs.map(function(z){ return z.st; }), x: zs.map(function(z){ return z.x; }), z: zs.map(function(z){ return z.z; }) };
        }''')
        chk(zinfo['n'] == 2 and all(s == 'walk' for s in zinfo['st']), 'C 雨隘丧尸 2 只初始 walk %s' % zinfo)

        # C1 连斩砍倒 → 2.5s 仍倒地 → 3.0s 转 rise → 3.8s 回 walk
        seq = await pg.evaluate('''() => {
            __t.reset();
            var sc = __t.scene(); __dao.monsters.forEach(function(x){ x.dead = true; x.t = 0; });
            var zs = __dao.Life.zombies(0).filter(function(z){ return z.k === 'zombie'; });
            var z = zs[0];
            __dao.player.x = z.x; __dao.player.z = z.z + 1.2; __dao.look.yaw = Math.PI;
            __dao.look.pitch = 0;
            __dao.strike();
            var out = { afterStrike: z.st, zt0: z.zt };
            var t = 10, sts = [];
            for (var i = 0; i < 25; i++){ t += 0.1; __dao.Life.update(0.1, t, 0); }
            sts.push(z.st);            // 2.5s
            for (var j = 0; j < 6; j++){ t += 0.1; __dao.Life.update(0.1, t, 0); }
            sts.push(z.st);            // 3.1s
            for (var k = 0; k < 8; k++){ t += 0.1; __dao.Life.update(0.1, t, 0); }
            sts.push(z.st);            // 3.9s
            out.seq = sts; return out;
        }''')
        chk(seq['afterStrike'] == 'down', 'C1 连斩砍倒丧尸 st=%s' % seq['afterStrike'])
        chk(seq['seq'][0] == 'down', 'C1 2.5s 仍倒地 %s' % seq['seq'])
        chk(seq['seq'][1] == 'rise', 'C1 3.1s 撑地起身 %s' % seq['seq'])
        chk(seq['seq'][2] == 'walk', 'C1 3.9s 已复起行走 %s' % seq['seq'])

        # C2 倒地后定身符镇住（走 Skills.cast 真实入口）→ 4s 后仍不起
        seq2 = await pg.evaluate('''() => {
            __t.reset();
            __dao.monsters.forEach(function(x){ x.dead = true; x.t = 0; });
            var zs = __dao.Life.zombies(0).filter(function(z){ return z.k === 'zombie'; });
            var z = zs[0];
            __dao.player.x = z.x; __dao.player.z = z.z + 1.2; __dao.look.yaw = Math.PI;
            __dao.strike(); var s1 = z.st;
            var cast = __dao.Skills.cast('seal');
            var s2 = z.st, sb = document.getElementById('bubble').textContent;
            var t = 20; for (var i = 0; i < 45; i++){ t += 0.1; __dao.Life.update(0.1, t, 0); }
            return { s1:s1, cast:cast, s2:s2, after4s:z.st, bubble:sb };
        }''')
        chk(seq2['s1'] == 'down', 'C2 先砍倒 %s' % seq2['s1'])
        chk(seq2['cast'] is True and seq2['s2'] == 'stopped', 'C2 定身符镇住 %s cast=%s' % (seq2['s2'], seq2['cast']))
        chk(seq2['after4s'] == 'stopped', 'C2 镇住 4s 后仍不起 %s' % seq2['after4s'])

        # C3 倒地后星火（火）打中 → 阻止复起
        seq3 = await pg.evaluate('''() => {
            __t.reset();
            __dao.monsters.forEach(function(x){ x.dead = true; x.t = 0; });
            var zs = __dao.Life.zombies(0).filter(function(z){ return z.k === 'zombie'; });
            var z = zs[1];
            z.st = 'down'; z.zt = 0;
            var r = __dao.Life.hurtZ(z, 'star');
            var t = 30; for (var i = 0; i < 45; i++){ t += 0.1; __dao.Life.update(0.1, t, 0); }
            return { r:r, st:z.st, stopped:z.st === 'stopped' };
        }''')
        chk(seq3['r'] is True and seq3['stopped'], 'C3 星火阻止复起 → %s' % seq3['st'])

        # C4 倒地中再挨连斩（普通攻击）不会阻止复起
        seq4 = await pg.evaluate('''() => {
            __t.reset();
            var zs = __dao.Life.zombies(0).filter(function(z){ return z.k === 'zombie'; });
            var z = zs[0]; z.st = 'down'; z.zt = 0;
            __dao.player.x = z.x; __dao.player.z = z.z + 1.2; __dao.look.yaw = Math.PI;
            __dao.monsters.forEach(function(x){ x.dead = true; x.t = 0; });
            __dao.strike();
            var t = 40; for (var i = 0; i < 38; i++){ t += 0.1; __dao.Life.update(0.1, t, 0); }
            return { st:z.st };
        }''')
        chk(seq4['st'] == 'walk', 'C4 倒地中再挨斩仍会复起 → %s' % seq4['st'])

        # D. 回归：原有三技能 + 普攻对怪仍工作
        reg = await pg.evaluate('''() => {
            __t.reset();
            var m = __dao.monsters[0]; m.skCD = 99; // 不让怪放技能
            __dao.player.x = m.x; __dao.player.z = m.z + 1.5; __dao.look.yaw = Math.PI;
            var hp0 = m.hp; __dao.strike(); var hp1 = m.hp;
            return { hp0:hp0, hp1:hp1, state:m.state };
        }''')
        chk(reg['hp1'] < reg['hp0'], 'D 回归 普攻仍伤怪 %s→%s' % (reg['hp0'], reg['hp1']))

        chk(len(errs) == 0, 'E 页面报错 0 (%d) %s' % (len(errs), errs[:2]))

        await b.close()

    print('  PASS %d / FAIL %d' % (len(ok), len(bad)))
    for x in bad:
        print('  FAIL:', x)
    print('V34TEST|n=%d|pass=%d|fail=%d|%s' % (len(ok) + len(bad), len(ok), len(bad), 'PASS' if not bad else 'FAIL'))
    return 0 if not bad else 2


asyncio.run(main())