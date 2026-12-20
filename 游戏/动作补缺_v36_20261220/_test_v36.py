# -*- coding: utf-8 -*-
# v3.6 动作补缺 v1.6 自检：精灵施法抬手 / 魔法师火球投掷 / 仙人御剑前倾 / 鹿低头吃草 / 兔竖耳抖动+三连跳 / 龙摆尾加速
# 另补 v1.5 边界值：仙人 2.0m/2.6m、鹿兔 2.5m/3.2m
import asyncio, os
from playwright.async_api import async_playwright

D = '/home/user/Doubao/chats/38460479976583170/道副本游戏'

HELPERS = r'''
window.__t36 = {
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
        await pg.goto('file://' + os.path.join(D, '万象世界_v36.html'), timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.Life && window.__dao.Life.cfg && window.__dao.monsters.length >= 5', timeout=90000)
        await pg.wait_for_timeout(1200)
        await pg.evaluate(HELPERS)

        # ---------- A. 配置 / 接线 ----------
        cfg = await pg.evaluate('() => __dao.Life.cfg')
        act = cfg.get('act') or {}
        chk(act.get('elfRaise', {}).get('armX') == 1.3, 'A1 PV.act.elfRaise 1.30 %s' % act.get('elfRaise'))
        mt = act.get('mageThrow', {})
        chk(mt.get('wind') == 0.55 and mt.get('swing') == 0.22 and mt.get('recover') == 0.40 and mt.get('dur') == 1.17 and mt.get('fireAt') == 0.77, 'A2 魔法师投掷时序 0.55/0.22/0.40/1.17/0.77 %s' % mt)
        idc = act.get('immortalDash', {})
        chk(idc.get('mult') == 2.2 and idc.get('lean') == 0.34 and idc.get('dur') == 1.8 and idc.get('cd') == 9.0, 'A3 仙人御剑 9s/1.8s/×2.2/前倾0.34 %s' % idc)
        dg = act.get('deerGraze', {})
        chk(dg.get('dur') == 2.8 and dg.get('headX') == 0.68 and dg.get('neckX') == 2.75, 'A4 鹿吃草 2.8s/头+0.68/颈Δ+2.75 %s' % dg)
        rj = act.get('rabbitJump', {})
        chk(rj.get('hops') == 3 and rj.get('hopH') == 0.12 and rj.get('cycle') == 0.42, 'A5 兔三连跳 3跳/0.12m %s' % rj)
        ds = act.get('dragonSurge', {})
        chk(ds.get('waveSlow') == 2.0 and ds.get('waveFast') == 5.6 and ds.get('orbitMult') == 1.45 and ds.get('tailAmp') == 1.10, 'A6 龙摆尾 2.0→5.6rad/s / 巡游×1.45 / 尾摆+110%% %s' % ds)
        ears = await pg.evaluate('''() => { __t36.step(0.02, 2, 100, 4); var rb = __t36.live(4).filter(function(o){ return o.k === 'rabbit'; })[0]; return { earL: !!(rb.rig.earL), earR: !!(rb.rig.earR) }; }''')
        chk(ears['earL'] and ears['earR'], 'A7 兔 rig 暴露 earL/earR %s' % ears)

        # ---------- B. 精灵 · 施法抬手 ----------
        r = await pg.evaluate('''() => {
            var li = __t36.live(1), e = li.filter(function(o){ return o.k === 'elf'; })[0];
            var P = __dao.pstat; P.dead = false; P.inv = 0; P.regenT = 0; P.shieldT = 0;
            var t = 200; t = __t36.step(0.05, 45, t, 1);              // 玩家默认在出生点，先走一步初始化
            P.hp = 60; __t36.put(e.x + 0.6, e.z);
            t = __t36.step(0.05, 40, t, 1);                            // 2s 治疗中
            var on = { on: e.pv.on, hp: P.hp, aL: e.rig.armL.rotation.x, aR: e.rig.armR.rotation.x };
            P.hp = 100; __t36.put(e.x + 12, e.z);
            t = __t36.step(0.05, 80, t, 1);                            // 4s 走远
            var off = { on: e.pv.on, aL: e.rig.armL.rotation.x, aR: e.rig.armR.rotation.x };
            return { on: on, off: off };
        }''')
        chk(r['on']['on'] > 0.9 and r['on']['aL'] < -1.0 and r['on']['aR'] < -1.0, 'B1 治疗中双臂前举 on=%.2f L=%.2f R=%.2f' % (r['on']['on'], r['on']['aL'], r['on']['aR']))
        chk(r['on']['hp'] > 61.0, 'B2 抬手期间回血正常 hp=%.2f' % r['on']['hp'])
        chk(r['off']['on'] < 0.1 and abs(r['off']['aL']) < 0.45 and abs(r['off']['aR']) < 0.45, 'B3 出圈后手臂回摆 L=%.2f R=%.2f' % (r['off']['aL'], r['off']['aR']))

        # ---------- C. 魔法师 · 火球投掷（表演，不伤人） ----------
        r = await pg.evaluate('''() => {
            var li = __t36.live(3), m = li.filter(function(o){ return o.k === 'mage'; })[0];
            var P = __dao.pstat; P.dead = false; P.inv = 0; P.regenT = 0; P.shieldT = 0; P.hp = 100; __dao.Life.shieldBreak();
            __t36.put(m.x + 20, m.z);
            var t = 300; t = __t36.step(0.05, 3, t, 3);
            var cd0 = m.pv.thCD, th0 = m.pv.throws;
            m.pv.thCD = 0.01; m.pv.thT = 0; m.pv.thFired = 0; m.pv.throws = 0;
            var armMax = -9, armMin = 9, glowMax = 0, mfFirst = null, mfLast = null, mfFrames = 0, firedIdx = -1, armedBefore = null;
            var samples = [];
            for (var i = 0; i < 46; i++){
                t = __t36.step(0.05, 1, t, 3);
                var arm = m.rig.armR.rotation.x, gl = m.rig.orb.material.emissiveIntensity;
                if (arm > armMax) armMax = arm;
                if (arm < armMin) armMin = arm;
                if (gl > glowMax) glowMax = gl;
                var fl = __dao.Life.fx().filter(function(q){ return q.kind === 'mfire'; });
                if (fl.length){
                    if (firedIdx < 0) firedIdx = i;
                    mfFrames++;
                    if (!mfFirst) mfFirst = [fl[0].x, fl[0].y, fl[0].z];
                    mfLast = [fl[0].x, fl[0].y, fl[0].z];
                }
                if (i < 20) samples.push([+m.pv.thT.toFixed(2), +arm.toFixed(2), fl.length]);
            }
            var rp = m.rig.root.position;
            var travel = mfFirst ? Math.hypot(mfLast[0] - mfFirst[0], mfLast[2] - mfFirst[2]) : -1;
            var firstRel = mfFirst ? [mfFirst[0] - rp.x, mfFirst[1], mfFirst[2] - rp.z] : null;
            var end = { thT: m.pv.thT, thCD: m.pv.thCD, throws: m.pv.throws, thFired: m.pv.thFired, arm: m.rig.armR.rotation.x, mf: __dao.Life.fx().filter(function(q){ return q.kind === 'mfire'; }).length };
            return { cd0: cd0, th0: th0, armMax: armMax, armMin: armMin, glowMax: glowMax, firedIdx: firedIdx, mfFrames: mfFrames, travel: travel, firstRel: firstRel, end: end, hp: P.hp, shieldT: P.shieldT, samples: samples };
        }''')
        chk(2.5 <= r['cd0'] <= 7.0 and r['th0'] == 0, 'C1 魔法师投掷 CD=%.2f（3–7s 周期内，已走 0.15s）throws=%d' % (r['cd0'], r['th0']))
        chk(r['armMax'] > 0.9, 'C2 蓄势举杖上扬 armMax=%.2f（目标 +1.10）' % r['armMax'])
        chk(r['glowMax'] > 3.6, 'C3 蓄势/掷出宝珠增亮 emissiveMax=%.2f' % r['glowMax'])
        chk(r['armMin'] < -1.4, 'C4 前挥过冲 armMin=%.2f（目标 -1.85）' % r['armMin'])
        chk(r['firedIdx'] >= 14 and r['mfFrames'] >= 10 and r['travel'] > 1.5, 'C5 第 %d 帧(≈%.2fs)掷出火球 存活 %d 帧 飞行 %.2fm' % (r['firedIdx'], (r['firedIdx'] + 1) * 0.05, r['mfFrames'], r['travel']))
        fr = r['firstRel'] or [99, 0, 99]
        chk(abs(fr[0]) < 2.0 and abs(fr[2]) < 2.0 and 0.8 < fr[1] < 3.2, 'C6 火球自法杖宝珠附近发出 rel=(%.2f, %.2f, %.2f)' % (fr[0], fr[1], fr[2]))
        chk(r['hp'] == 100 and r['shieldT'] == 0, 'C7 表演火球不伤玩家 hp=%s shieldT=%s' % (r['hp'], r['shieldT']))
        chk(r['end']['thT'] == 0 and r['end']['thCD'] > 6.5 and r['end']['throws'] == 1 and abs(r['end']['arm'] + 0.15) < 0.2, 'C8 1.17s 后收势回 CD=%.2f throws=%d arm=%.2f' % (r['end']['thCD'], r['end']['throws'], r['end']['arm']))
        chk(r['end']['mf'] == 0, 'C9 火球 1.1s 后消散 n=%d' % r['end']['mf'])
        # 第二次 + 冷却中不掷
        r2 = await pg.evaluate('''() => {
            var li = __t36.live(3), m = li.filter(function(o){ return o.k === 'mage'; })[0];
            var t = 420; t = __t36.step(0.05, 20, t, 3);     // 1s 冷却中
            var midThrow = m.pv.throws;
            m.pv.thCD = 0.01;
            t = __t36.step(0.05, 2, t, 3);
            var s = { throws: m.pv.throws, thT: m.pv.thT };
            t = __t36.step(0.05, 30, t, 3);                  // 1.5s 后走完
            var e = { throws: m.pv.throws, thT: m.pv.thT, cd: m.pv.thCD };
            return { midThrow: midThrow, s: s, e: e };
        }''')
        chk(r2['midThrow'] == 1 and r2['s']['throws'] == 2 and r2['s']['thT'] > 0, 'C10 冷却中不掷，CD 到点第 2 次 throws=%d' % r2['s']['throws'])
        chk(r2['e']['thT'] == 0 and r2['e']['cd'] > 6, 'C11 第 2 次收势再进 CD=%.2f' % r2['e']['cd'])

        # ---------- D. 仙人 · 御剑前倾加速 ----------
        r = await pg.evaluate("""() => {
            var li = __t36.live(1), im = li.filter(function(o){ return o.k === 'immortal'; })[0];
            var P = __dao.pstat; P.dead = false; P.shieldT = 0; P.hp = 100;
            __t36.put(im.x + 25, im.z + 10);                 // 远离，不触发赐福
            var t = 500; t = __t36.step(0.05, 2, t, 1);
            var init = { dashCD: im.pv.dashCD, dashT: im.pv.dashT, dashes: im.pv.dashes };
            var sp = im.sp;
            var eff = function(tv){ return tv * sp * 0.6 + im.pv.orbX; };
            // 平静期相位速率
            im.pv.dashCD = 999; im.pv.dashT = 0;
            var t0 = t, e0 = eff(t0);
            t = __t36.step(0.05, 10, t, 1);                  // 0.5s
            var calmDelta = eff(t) - e0, calmDt = t - t0;
            // 触发
            im.pv.dashCD = 0.01; im.pv.dashT = 0; im.pv.dashes = 0; im.pv.tem = 0;
            t = __t36.step(0.05, 2, t, 1);
            var trig = { dashes: im.pv.dashes, dashT: im.pv.dashT, cd: im.pv.dashCD };
            t = __t36.step(0.05, 14, t, 1);                  // 再 0.7s（总计 0.8s，中段）
            var mid = { dashT: im.pv.dashT, rx: im.rig.root.rotation.x, rz: im.rig.root.rotation.z, y: im.rig.root.position.y, streaks: __dao.Life.fx().filter(function(q){ return q.kind === 'streak'; }).length };
            var t1 = t, e1 = eff(t1);
            t = __t36.step(0.05, 10, t, 1);                  // 0.5s 冲刺中
            var boostDelta = eff(t) - e1, boostDt = t - t1;
            // 走完
            t = __t36.step(0.05, 20, t, 1);                  // 再 1.0s → 冲刺应结束
            var end = { dashT: im.pv.dashT, rx: im.rig.root.rotation.x, cd: im.pv.dashCD, dashes: im.pv.dashes };
            t = __t36.step(0.05, 20, t, 1);                  // 1.0s 后光尾散尽、回平静
            var calm2 = { rx: im.rig.root.rotation.x, streaks: __dao.Life.fx().filter(function(q){ return q.kind === 'streak'; }).length };
            var t2 = t, e2 = eff(t2);
            t = __t36.step(0.05, 10, t, 1);
            var calmDelta2 = eff(t) - e2, calmDt2 = t - t2;
            return { init: init, sp: sp, calmDelta: calmDelta, calmDt: calmDt, trig: trig, mid: mid, boostDelta: boostDelta, boostDt: boostDt, end: end, calm2: calm2, calmDelta2: calmDelta2, calmDt2: calmDt2, hp: P.hp };
        }""")
        sp = r['sp']
        chk(0 <= r['init']['dashCD'] <= 9.0 and r['init']['dashT'] >= 0, 'D1 仙人冲刺周期 9s 内状态合法 dashCD=%.2f dashT=%.2f' % (r['init']['dashCD'], r['init']['dashT']))
        chk(r['trig']['dashes'] == 1 and r['trig']['dashT'] > 1.5 and r['trig']['cd'] > 8.5, 'D2 CD 到点御剑冲刺 dashes=%d dashT=%.2f cd=%.2f' % (r['trig']['dashes'], r['trig']['dashT'], r['trig']['cd']))
        chk(r['mid']['rx'] > 0.28 and r['mid']['rx'] <= 0.36, 'D3 冲刺中前倾 rotation.x=%.3f（目标 0.34）' % r['mid']['rx'])
        chk(abs(r['mid']['rz']) < 0.03, 'D4 前倾时侧摆收起 rot.z=%.3f' % r['mid']['rz'])
        chk(r['mid']['streaks'] >= 2, 'D5 冲刺中身后有淡金光尾 n=%d' % r['mid']['streaks'])
        exp_boost = r['boostDt'] * sp * 0.6 * 2.2; exp_calm = r['calmDt'] * sp * 0.6
        chk(abs(r['boostDelta'] - exp_boost) < 0.03, 'D6 冲刺巡游提速 ×2.2：Δ相位=%.4f（期望 %.4f，平静 %.4f）' % (r['boostDelta'], exp_boost, r['calmDelta']))
        chk(abs(r['calmDelta'] - exp_calm) < 0.02, 'D7 平静期巡游原速 Δ=%.4f（期望 %.4f）' % (r['calmDelta'], exp_calm))
        chk(r['end']['dashT'] == 0 and abs(r['end']['rx']) < 0.02 and r['end']['cd'] > 6.5 and r['end']['dashes'] == 1, 'D8 1.8s 后收势 dashT=%.2f rx=%.3f cd=%.2f' % (r['end']['dashT'], r['end']['rx'], r['end']['cd']))
        chk(r['calm2']['streaks'] == 0 and abs(r['calm2']['rx']) < 0.02, 'D9 光尾淡尽、回平静 rx=%.3f n=%d' % (r['calm2']['rx'], r['calm2']['streaks']))
        chk(abs(r['calmDelta2'] - r['calmDt2'] * sp * 0.6) < 0.02 and r['hp'] == 100, 'D10 冲刺后恢复原速且不伤玩家 Δ=%.4f hp=%s' % (r['calmDelta2'], r['hp']))

        # ---------- E. 鹿 · 低头吃草 ----------
        r = await pg.evaluate('''() => {
            var li = __t36.live(1), d = li.filter(function(o){ return o.k === 'deer'; })[0];
            var P = __dao.pstat; P.dead = false;
            __t36.put(d.x + 14, d.z);                        // 远处，不触发逃跑
            var t = 600; t = __t36.step(0.05, 2, t, 1);
            var init = { grazeT: d.pv.grazeT, grazeCD: d.pv.grazeCD, grazes: d.pv.grazes };
            d.pv.st = 'calm'; d.pv.grazeT = 0; d.pv.grazeCD = 0.01; d.pv.grazes = 0;
            t = __t36.step(0.05, 2, t, 1);
            var trig = { grazes: d.pv.grazes, grazeT: d.pv.grazeT };
            t = __t36.step(0.05, 14, t, 1);                  // 0.7s，应进入低头
            var low = { neck: d.rig.neck.rotation.x, head: d.rig.head.rotation.x, grazeT: d.pv.grazeT };
            var hs = [];
            for (var i = 0; i < 12; i++){ t = __t36.step(0.05, 1, t, 1); hs.push(d.rig.head.rotation.x); }
            var hmin = Math.min.apply(null, hs), hmax = Math.max.apply(null, hs);
            // 结束
            for (var j = 0; j < 80 && d.pv.grazeT > 0; j++){ t = __t36.step(0.05, 1, t, 1); }
            var cdAfter = d.pv.grazeCD;
            t = __t36.step(0.05, 4, t, 1);
            var up = { neck: d.rig.neck.rotation.x, head: d.rig.head.rotation.x, grazeT: d.pv.grazeT, grazeCD: cdAfter };
            return { init: init, trig: trig, low: low, hmin: hmin, hmax: hmax, up: up };
        }''')
        chk(0 <= r['init']['grazeCD'] <= 13.5 and 0 <= r['init']['grazeT'] < 2.8, 'E1 鹿吃草周期 13.5s 内状态合法 grazeCD=%.2f grazeT=%.2f' % (r['init']['grazeCD'], r['init']['grazeT']))
        chk(r['trig']['grazes'] == 1 and r['trig']['grazeT'] > 2.5, 'E2 到点低头吃草 grazes=%d grazeT=%.2f（2.8s）' % (r['trig']['grazes'], r['trig']['grazeT']))
        chk(r['low']['neck'] > 1.8 and r['low']['neck'] <= 2.21 and r['low']['head'] > 0.55, 'E3 颈下压 -0.55→+2.20 / 头 +0.68 neck=%.2f head=%.2f' % (r['low']['neck'], r['low']['head']))
        chk(r['hmax'] - r['hmin'] > 0.04, 'E4 低头啃草小幅咀嚼 6.5Hz 波动 %.3f' % (r['hmax'] - r['hmin']))
        chk(abs(r['up']['neck'] + 0.55) < 0.03 and abs(r['up']['head']) < 0.30 and r['up']['grazeT'] == 0, 'E5 2.8s 后抬头回位 neck=%.2f head=%.2f' % (r['up']['neck'], r['up']['head']))
        chk(9.5 <= r['up']['grazeCD'] <= 13.5, 'E6 吃草后进冷却 %.2fs（9.5–13.5s）' % r['up']['grazeCD'])
        # 逃跑打断吃草
        r = await pg.evaluate('''() => {
            var li = __t36.live(1), d = li.filter(function(o){ return o.k === 'deer'; })[0];
            var P = __dao.pstat; P.dead = false;
            d.pv.st = 'calm'; d.pv.armed = true; d.pv.t = 0; d.pv.grazeT = 1.6; d.pv.grazes = 5;
            __t36.put(d.x + 14, d.z);
            var t = 700; t = __t36.step(0.05, 6, t, 1);
            var g = { neck: d.rig.neck.rotation.x, grazeT: d.pv.grazeT };
            var rp = d.rig.root.position; __t36.put(rp.x - 2.0, rp.z);
            t = __t36.step(0.05, 3, t, 1);
            var flee = { st: d.pv.st, grazeT: d.pv.grazeT, neck: d.rig.neck.rotation.x };
            for (var i = 0; i < 140 && d.pv.st !== 'calm'; i++){ t = __t36.step(0.05, 1, t, 1); }
            var home = { st: d.pv.st, neck: d.rig.neck.rotation.x, head: d.rig.head.rotation.x, grazes: d.pv.grazes, grazeCD: d.pv.grazeCD };
            return { g: g, flee: flee, home: home };
        }''')
        chk(r['g']['grazeT'] > 1.0 and r['g']['neck'] > 1.8, 'E7 吃草中（间隔 0.3s）颈仍低 grazeT=%.2f neck=%.2f' % (r['g']['grazeT'], r['g']['neck']))
        chk(r['flee']['st'] == 'flee' and r['flee']['grazeT'] == 0, 'E8 玩家靠近 2m 打断吃草 st=%s grazeT=%s' % (r['flee']['st'], r['flee']['grazeT']))
        chk(r['home']['st'] == 'calm' and abs(r['home']['neck'] + 0.55) < 0.03 and r['home']['grazes'] == 5 and r['home']['grazeCD'] >= 4.0, 'E9 逃回后颈回 -0.55 且 4s 内不再吃 neck=%.2f grazeCD=%.2f grazes=%d' % (r['home']['neck'], r['home']['grazeCD'], r['home']['grazes']))

        # ---------- F. 兔 · 三连跳 + 竖耳抖动 ----------
        r = await pg.evaluate('''() => {
            var li = __t36.live(2), rb = li.filter(function(o){ return o.k === 'rabbit'; })[0];
            var P = __dao.pstat; P.dead = false;
            __t36.put(rb.x + 30, rb.z);
            var t = 800; t = __t36.step(0.02, 2, t, 2);
            rb.pv.st = 'calm'; rb.pv.armed = true; rb.pv.t = 0;
            var ys = [], t2 = t;
            for (var i = 0; i < 122; i++){ t2 += 0.02; __dao.Life.update(0.02, t2, 2); ys.push(rb.rig.root.position.y); }
            var peaks = 0, maxY = 0, run = 0, maxRun = 0, lowT = 0;
            for (var k = 0; k < ys.length; k++){
                if (ys[k] > maxY) maxY = ys[k];
                if (k > 0 && k < ys.length - 1 && ys[k] > 0.06 && ys[k] >= ys[k-1] && ys[k] > ys[k+1]) peaks++;
                if (ys[k] < 0.004){ run++; if (run > maxRun) maxRun = run; } else run = 0;
            }
            // 竖耳抖动：12s 采样
            var twMax = 0, twBig = 0, zMin = 9, zMax = -9, n = 0;
            for (var j = 0; j < 600; j++){ t2 += 0.02; __dao.Life.update(0.02, t2, 2); var e = Math.abs(rb.rig.earL.rotation.x); if (e > twMax) twMax = e; if (e > 0.03) twBig++; var z = rb.rig.earL.rotation.z; if (z < zMin) zMin = z; if (z > zMax) zMax = z; n++; }
            return { peaks: peaks, maxY: maxY, restFrames: maxRun, twMax: twMax, twBig: twBig, twN: n, zMin: zMin, zMax: zMax };
        }''')
        chk(3 <= r['peaks'] <= 4, 'F1 三连跳节奏：2.44s 窗口内 3–4 个跳峰 = %d' % r['peaks'])
        chk(0.11 <= r['maxY'] <= 0.121, 'F2 单跳高度 0.12m maxY=%.3f' % r['maxY'])
        chk(r['restFrames'] >= 20, 'F3 三连跳后有静立停顿 rest=%.2fs（≥0.40s）' % (r['restFrames'] * 0.02))
        chk(r['twMax'] > 0.12 and r['twBig'] < r['twN'] * 0.25, 'F4 竖耳偶发抖动 amp=%.2f 触发帧占比 %.0f%%（偶发）' % (r['twMax'], 100.0 * r['twBig'] / r['twN']))
        chk(r['zMin'] >= 0.0 and r['zMax'] <= 0.18, 'F5 耳朵开合随跳幅 z∈[%.2f, %.2f]' % (r['zMin'], r['zMax']))
        # 逃跑贴背 / 警觉竖耳抖
        r = await pg.evaluate('''() => {
            var li = __t36.live(2), rb = li.filter(function(o){ return o.k === 'rabbit'; })[0];
            var P = __dao.pstat; P.dead = false;
            rb.pv.st = 'calm'; rb.pv.armed = true; rb.pv.t = 0;
            var rp0 = rb.rig.root.position; __t36.put(rp0.x - 2.0, rp0.z);
            var t = 900; t = __t36.step(0.02, 8, t, 2);
            var fleeEars = { st: rb.pv.st, ear: rb.rig.earL.rotation.x, earR: rb.rig.earR.rotation.x };
            for (var i = 0; i < 120 && rb.pv.st !== 'wait'; i++){ t = __t36.step(0.02, 1, t, 2); }
            var ws = [];
            for (var j = 0; j < 25; j++){ t = __t36.step(0.02, 1, t, 2); ws.push(rb.rig.earL.rotation.x); }
            var wmin = Math.min.apply(null, ws), wmax = Math.max.apply(null, ws);
            return { fleeEars: fleeEars, stWait: rb.pv.st, wmin: wmin, wmax: wmax };
        }''')
        chk(r['fleeEars']['st'] == 'flee' and 0.45 <= r['fleeEars']['ear'] <= 0.65, 'F6 逃跑时双耳贴背 0.55 st=%s ear=%.2f' % (r['fleeEars']['st'], r['fleeEars']['ear']))
        chk(r['stWait'] == 'wait' and (r['wmax'] - r['wmin']) > 0.2, 'F7 警觉 wait 时竖耳快抖 幅度 %.2f' % (r['wmax'] - r['wmin']))

        # ---------- G. 龙 · 摆尾加速 ----------
        r = await pg.evaluate("""() => {
            var li = __t36.live(5), dg = li.filter(function(o){ return o.k === 'dragon'; })[0];
            var P = __dao.pstat; P.dead = false; P.hp = 100; P.inv = 0;
            __t36.put(dg.x + 25, dg.z);
            var t = 1000; t = __t36.step(0.05, 4, t, 5);
            var init = { surges: dg.pv.surges, surgeT: dg.pv.surgeT, surgeCD: dg.pv.surgeCD, sp: dg.sp };
            var sp = dg.sp;
            var wEff = function(tv){ return tv * 2.0 + dg.pv.waveX; };
            var oEff = function(tv){ return tv * sp * 0.6 + dg.pv.orbX; };
            // 先卡住不自动触发，测平静基线（3s）
            dg.pv.surgeCD = 999; dg.pv.surgeT = 0;
            t = __t36.step(0.05, 10, t, 5);
            dg.pv.surgeCD = 999; dg.pv.surgeT = 0;
            var t0 = t, w0 = wEff(t0), o0 = oEff(t0), calmMax = 0;
            for (var i = 0; i < 60; i++){ t = __t36.step(0.05, 1, t, 5); var ax = Math.abs(dg.rig.segs[6].position.x); if (ax > calmMax) calmMax = ax; }
            var calmDwp = wEff(t) - w0, calmOrb = oEff(t) - o0, calmDt = t - t0;
            // 触发冲刺
            dg.pv.surgeT = 0; dg.pv.surgeCD = 0.01; dg.pv.surges = 0;
            t = __t36.step(0.05, 2, t, 5);
            var trig = { surges: dg.pv.surges, surgeT: dg.pv.surgeT, cd: dg.pv.surgeCD };
            var t1 = t, w1 = wEff(t1), o1 = oEff(t1);
            var surgeMax = 0;
            for (var j = 0; j < 20; j++){ t = __t36.step(0.05, 1, t, 5); var ax2 = Math.abs(dg.rig.segs[6].position.x); if (ax2 > surgeMax) surgeMax = ax2; }
            var surgeDwp = wEff(t) - w1, surgeOrb = oEff(t) - o1, surgeDt = t - t1;
            for (var k = 0; k < 22; k++){ t = __t36.step(0.05, 1, t, 5); var ax3 = Math.abs(dg.rig.segs[6].position.x); if (ax3 > surgeMax) surgeMax = ax3; }
            var end = { surgeT: dg.pv.surgeT, cd: dg.pv.surgeCD, surges: dg.pv.surges };
            // 结束后回平静
            dg.pv.surgeCD = 999;
            t = __t36.step(0.05, 20, t, 5);
            var t2 = t, w2 = wEff(t2), calmMax2 = 0;
            for (var m = 0; m < 60; m++){ t = __t36.step(0.05, 1, t, 5); var ax4 = Math.abs(dg.rig.segs[6].position.x); if (ax4 > calmMax2) calmMax2 = ax4; }
            var calmDwp2 = wEff(t) - w2, calmDt2 = t - t2;
            return { init: init, sp: sp, calmMax: calmMax, calmDwp: calmDwp, calmOrb: calmOrb, calmDt: calmDt, trig: trig, surgeMax: surgeMax, surgeDwp: surgeDwp, surgeOrb: surgeOrb, surgeDt: surgeDt, end: end, calmMax2: calmMax2, calmDwp2: calmDwp2, calmDt2: calmDt2, hp: P.hp };
        }""")
        sp = r['sp']
        chk(3.7 <= r['init']['surgeCD'] <= 7.0 and r['init']['surgeT'] == 0 and r['init']['surges'] == 0, 'G1 龙初始摆尾 CD=%.2f（4–7s，已走 0.2s）' % r['init']['surgeCD'])
        chk(abs(r['calmDwp'] - r['calmDt'] * 2.0) < 0.08, 'G2 平静波相位 2.0rad/s：%.2fs Δ=%.3f（期望 %.2f）' % (r['calmDt'], r['calmDwp'], r['calmDt'] * 2.0))
        chk(abs(r['surgeDwp'] - r['surgeDt'] * 5.6) < 0.08, 'G3 摆尾加速期波相位 5.6rad/s：%.2fs Δ=%.3f（期望 %.2f）' % (r['surgeDt'], r['surgeDwp'], r['surgeDt'] * 5.6))
        chk(r['trig']['surges'] == 1 and r['trig']['surgeT'] > 1.8 and r['trig']['cd'] > 8.3, 'G4 CD 到点摆尾加速 surges=%d surgeT=%.2f cd=%.2f' % (r['trig']['surges'], r['trig']['surgeT'], r['trig']['cd']))
        chk(r['surgeMax'] > r['calmMax'] * 1.6 and r['surgeMax'] <= 0.90, 'G5 尾端摆幅放大 平静 %.3f → 加速 %.3f（×%.1f）' % (r['calmMax'], r['surgeMax'], r['surgeMax'] / max(r['calmMax'], 1e-6)))
        exp_o_calm = r['calmDt'] * sp * 0.6; exp_o_surge = r['surgeDt'] * sp * 0.6 * 1.45
        chk(abs(r['surgeOrb'] - exp_o_surge) < 0.03 and abs(r['calmOrb'] - exp_o_calm) < 0.03, 'G6 巡游相位：平静 %.2fs %.3f（望 %.3f）/ 加速 %.2fs %.3f（望 %.3f，×1.45）' % (r['calmDt'], r['calmOrb'], exp_o_calm, r['surgeDt'], r['surgeOrb'], exp_o_surge))
        chk(r['end']['surgeT'] <= 0.05 and r['end']['cd'] > 6.0 and r['end']['surges'] == 1, 'G7 2.0s 后收势进 8.5s CD cd=%.2f' % r['end']['cd'])
        chk(r['calmMax2'] <= 0.46 and abs(r['calmDwp2'] - r['calmDt2'] * 2.0) < 0.08 and r['hp'] == 100, 'G8 结束后回平静 摆幅 %.3f / 波相位 %.2f / hp=%s' % (r['calmMax2'], r['calmDwp2'], r['hp']))

        # ---------- H. v1.5 边界值补测（仙人 2.0/2.6m；鹿兔 2.5/3.2m） ----------
        r = await pg.evaluate('''() => {
            var li = __t36.live(1), im = li.filter(function(o){ return o.k === 'immortal'; })[0];
            var P = __dao.pstat; P.dead = false; P.bless = 0;
            var rOld = im.r; im.r = 0;                       // 固定原位（不绕圈），精测边界
            var t = 1200; t = __t36.step(0.05, 2, t, 1);
            var bp = im.rig.root.position;
            im.pv.armed = true; im.pv.n = 0;
            __t36.put(bp.x + 2.05, bp.z);
            t = __t36.step(0.05, 6, t, 1);
            var o1 = { bless: P.bless, armed: im.pv.armed };                // 2.05m 外：不触发
            __t36.put(bp.x + 1.98, bp.z);
            t = __t36.step(0.05, 6, t, 1);
            var i1 = { bless: P.bless, armed: im.pv.armed };                // 1.98m 内：触发第 1 枚
            __t36.put(bp.x + 2.55, bp.z);
            t = __t36.step(0.05, 6, t, 1);
            var o2 = { armed: im.pv.armed };                                // 2.55m（≤2.6）：未重新武装
            __t36.put(bp.x + 2.65, bp.z);
            t = __t36.step(0.05, 3, t, 1);
            var o3 = { armed: im.pv.armed };                                // 2.65m（>2.6）：重新武装
            __t36.put(bp.x + 1.9, bp.z);
            t = __t36.step(0.05, 6, t, 1);
            var i2 = { bless: P.bless };                                    // 再靠近：第 2 枚
            im.r = rOld;
            return { o1: o1, i1: i1, o2: o2, o3: o3, i2: i2 };
        }''')
        chk(r['o1']['bless'] == 0 and r['o1']['armed'] is True, 'H1 仙人 2.05m 外不赐福 bless=%d' % r['o1']['bless'])
        chk(r['i1']['bless'] == 1 and r['i1']['armed'] is False, 'H2 仙人 1.98m 内触发第 1 枚 bless=%d' % r['i1']['bless'])
        chk(r['o2']['armed'] is False, 'H3 仙人 2.55m（≤2.6m）不重新武装 armed=%s' % r['o2']['armed'])
        chk(r['o3']['armed'] is True, 'H4 仙人 2.65m（>2.6m）重新武装 armed=%s' % r['o3']['armed'])
        chk(r['i2']['bless'] == 2, 'H5 仙人再靠近第 2 枚 bless=%d' % r['i2']['bless'])
        r = await pg.evaluate('''() => {
            var out = {};
            for (var q = 0; q < 2; q++){
                var idx = q === 0 ? 1 : 2, kind = q === 0 ? 'deer' : 'rabbit';
                var li = __t36.live(idx), o = li.filter(function(x){ return x.k === kind; })[0];
                var P = __dao.pstat; P.dead = false;
                var rOld = o.r; o.r = 0;
                var t = 1400 + q * 100; t = __t36.step(0.05, 2, t, idx);
                o.pv.st = 'calm'; o.pv.armed = true; o.pv.t = 0; if (o.pv.grazeCD != null) o.pv.grazeCD = 999; if (o.pv.grazeT != null) o.pv.grazeT = 0;
                var bp = o.rig.root.position;
                __t36.put(bp.x + 2.55, bp.z); t = __t36.step(0.05, 4, t, idx);
                var a = { st: o.pv.st };                                          // 2.55m 外：不逃
                __t36.put(bp.x + 2.45, bp.z); t = __t36.step(0.05, 3, t, idx);
                var b = { st: o.pv.st };                                          // 2.45m 内：逃
                // 复位再测重新武装边界
                o.pv.st = 'calm'; o.pv.armed = false; o.pv.t = 0;
                o.rig.root.position.x = bp.x; o.rig.root.position.z = bp.z;
                __t36.put(bp.x + 3.10, bp.z); t = __t36.step(0.05, 4, t, idx);
                var c = { armed: o.pv.armed };                                    // 3.10m（≤3.2）：未重新武装
                __t36.put(bp.x + 3.30, bp.z); t = __t36.step(0.05, 3, t, idx);
                var d = { armed: o.pv.armed };                                    // 3.30m（>3.2）：重新武装
                o.r = rOld;
                out[kind] = { a: a, b: b, c: c, d: d };
            }
            return out;
        }''')
        for kind, nm in (('deer', '鹿'), ('rabbit', '兔')):
            h = r[kind]
            chk(h['a']['st'] == 'calm' and h['b']['st'] == 'flee', 'H6 %s 2.55m 外不逃 / 2.45m 内受惊 %s→%s' % (nm, h['a']['st'], h['b']['st']))
            chk(h['c']['armed'] is False and h['d']['armed'] is True, 'H7 %s 3.10m 不重新武装 / 3.30m 重新武装 %s→%s' % (nm, h['c']['armed'], h['d']['armed']))

        # ---------- I. 无报错 ----------
        chk(len(errs) == 0, 'I 页面报错 0 (%d) %s' % (len(errs), errs[:2]))

        await b.close()

    print('  PASS %d / FAIL %d' % (len(ok), len(bad)))
    for x in bad:
        print('  FAIL:', x)
    print('V36TEST|n=%d|pass=%d|fail=%d|%s' % (len(ok) + len(bad), len(ok), len(bad), 'PASS' if not bad else 'FAIL'))
    return 0 if not bad else 2


asyncio.run(main())