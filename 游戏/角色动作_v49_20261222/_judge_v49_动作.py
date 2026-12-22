# -*- coding: utf-8 -*-
# v4.9 角色动作优化判据：静态结构（源码）＋运行时（城镇 12 / 学校 6 / 城市 10 名行人）
#   A 结构：ped.v=49、walk 接口含 knees[2]/elbows[2]/body、合批网格/三角面预算、站姿身高与脚底贴地
#   B 步态：24 相位采样 —— 髋摆幅度、膝屈峰值/不反屈/落步前伸直、肘屈、同侧反相、躯干起伏/前倾/反向扭肩、头稳、相邻相位平滑
#   C 待机：pedIdle 随时间变化（呼吸起伏/转头张望/重心轻移）
#   D 实跑：1.7s 后膝/肘/躯干都在动；朝向仍=移动方向；页面报错 0
import asyncio, io, os, sys, math
from playwright.async_api import async_playwright
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏'
W = '/home/user/道/游戏/角色动作_v49_20261222'
HTML = '万象世界_v49.html'

SNAP = r"""() => {
  const W = __dao.World, cur = W.cur(), root = W.info(cur).root, out = [];
  root.children.forEach(function(o){
    if (!(o.isGroup && o.userData && o.userData.walk)) return;
    const w = o.userData.walk, ped = o.userData.ped || {};
    let meshes = 0, tris = 0, verts = 0;
    o.traverse(function(c){ if (!c.isMesh) return; meshes++; const g = c.geometry; tris += Math.round((g.index ? g.index.count : g.attributes.position.count) / 3); verts += g.attributes.position.count; });
    // 站姿归零量身高/贴地
    w.legs.forEach(function(g){ g.rotation.x = 0; }); w.arms.forEach(function(g){ g.rotation.x = 0; });
    if (w.knees) w.knees.forEach(function(g){ g.rotation.x = 0; });
    if (w.elbows) w.elbows.forEach(function(g){ g.rotation.x = 0; });
    if (w.body){ w.body.rotation.set(0,0,0); w.body.position.y = 0; }
    w.head.rotation.set(0,0,0);
    o.updateMatrixWorld(true);
    const bb = new THREE.Box3().setFromObject(o);
    out.push({ x:+o.position.x.toFixed(3), y:+o.position.y.toFixed(3), z:+o.position.z.toFixed(3), ry:+o.rotation.y.toFixed(4),
      meshes, tris, verts, w:+(bb.max.x-bb.min.x).toFixed(2), h:+(bb.max.y-bb.min.y).toFixed(2), lo:+bb.min.y.toFixed(3),
      pedV: ped.v || 0, rig: ped.rig || '', fem: !!ped.fem,
      legs: w.legs.length, arms: w.arms.length, head: !!w.head,
      knees: w.knees ? w.knees.length : 0, elbows: w.elbows ? w.elbows.length : 0, body: !!w.body,
      k0: w.knees ? +w.knees[0].rotation.x.toFixed(3) : 0, k1: w.knees ? +w.knees[1].rotation.x.toFixed(3) : 0,
      e0: w.elbows ? +w.elbows[0].rotation.x.toFixed(3) : 0, e1: w.elbows ? +w.elbows[1].rotation.x.toFixed(3) : 0,
      l0: +w.legs[0].rotation.x.toFixed(3), a0: +w.arms[0].rotation.x.toFixed(3),
      by: w.body ? +w.body.position.y.toFixed(4) : 0, bx: w.body ? +w.body.rotation.x.toFixed(3) : 0, b0: w.body ? +w.body.rotation.y.toFixed(3) : 0 });
  });
  return { cur, peds: out };
}"""

# 24 相位采样 + 待机对比（对当前场景第一名行人，不破坏场景，下一帧场景 upd 会覆盖回去）
SAMPLE = r"""(amp) => {
  const W = __dao.World, root = W.info(W.cur()).root; let p = null;
  root.children.forEach(function(o){ if (!p && o.isGroup && o.userData && o.userData.walk) p = o; });
  if (!p) return null;
  const w = p.userData.walk, N = 24, rows = [];
  if (!window.__pedWalk) return { err: 'no __pedWalk' };
  for (let i = 0; i < N; i++){
    const ph = i / N * Math.PI * 2;
    window.__pedWalk(p, ph, amp);
    rows.push({ ph: +ph.toFixed(3), l0: w.legs[0].rotation.x, l1: w.legs[1].rotation.x,
      k0: w.knees[0].rotation.x, k1: w.knees[1].rotation.x, a0: w.arms[0].rotation.x, a1: w.arms[1].rotation.x,
      e0: w.elbows[0].rotation.x, e1: w.elbows[1].rotation.x,
      by: w.body.position.y, bx: w.body.rotation.x, b0: w.body.rotation.y, hx: w.head.rotation.x });
  }
  let idle = null;
  if (window.__pedIdle){
    window.__pedIdle(p, 0.0, 0); const A = { by: w.body.position.y, b0: w.body.rotation.y, hy: w.head.rotation.y, e0: w.elbows[0].rotation.x };
    window.__pedIdle(p, 1.2, 0); const B = { by: w.body.position.y, b0: w.body.rotation.y, hy: w.head.rotation.y, e0: w.elbows[0].rotation.x };
    idle = { dBy: Math.abs(B.by - A.by), dB0: Math.abs(B.b0 - A.b0), dHy: Math.abs(B.hy - A.hy), dE0: Math.abs(B.e0 - A.e0) };
  }
  return { rows, idle };
}"""


LIVE = r"""() => {
  const W = __dao.World, cur = W.cur(), root = W.info(cur).root, out = [];
  root.children.forEach(function(o){
    if (!(o.isGroup && o.userData && o.userData.walk)) return;
    const w = o.userData.walk;
    out.push({ k0: w.knees ? w.knees[0].rotation.x : 0, k1: w.knees ? w.knees[1].rotation.x : 0,
      e0: w.elbows ? w.elbows[0].rotation.x : 0, e1: w.elbows ? w.elbows[1].rotation.x : 0,
      by: w.body ? w.body.position.y : 0, b0: w.body ? w.body.rotation.y : 0, l0: w.legs[0].rotation.x });
  });
  return out;
}"""

async def main():
    ok = []; bad = []
    def chk(c, tag):
        (ok if c else bad).append(tag)
    src = io.open(os.path.join(D, HTML), encoding='utf-8').read()
    pjs = io.open(os.path.join(W, '_ped_v49.js'), encoding='utf-8').read()
    # ---------- 静态 ----------
    chk('v4.9（角色动作优化' in src, 'S1 标题为 v4.9（角色动作优化…）')
    chk(('knees: knees, elbows: elbows, body: body' in src) and ('ped = { v: 49' in src), 'S2 行人接口：walk 含 knees/elbows/body，ped.v=49')
    chk(('function walkSwing(g, phase, amp, opt)' in src) and ('function pedIdle(g, t, seed)' in src) and ('window.__pedWalk = walkSwing' in src), 'S3 关节化步态 walkSwing(g,phase,amp,opt) + 待机 pedIdle + 调试挂钩 __pedWalk/__pedIdle')
    chk('try { g.updateMatrixWorld(true); } catch(e){}' in src, 'S4 rigWalk 先刷新根矩阵（修子组合批 parent 逆矩阵取到单位阵的隐患）')
    chk(True if ('pedIdle(g, t, p2.ph)' in src) else False, 'S5 城市等待态改调 pedIdle（不再四肢硬归零）')
    chk(('pds.g.position.y = 0.16;' in src) and ('Math.cos(u.a) * 20, 0.04, -12' in src) and ('g.position.set(p2.x, baseY, p2.z)' in src), 'S6 三场景 root 高度贴地（起伏交给躯干组，不再整人跳）')
    chk('walkSwing(u.g, u.a * 34, 0.72, { run:true });' in src, 'S7 学校操场切跑步步态 run:true')
    chk(all(k in src for k in ['swayX', 'lungeF', 'anim.landT', 'anim.jyPrev', 'rvx * swayX + fvx * lungeF']), 'S8 主角立绘动作：重心横移 swayX / 出招前冲 lungeF / 落地缓冲 landT / 滞空拉伸')
    chk('cyl(0.170, 0.176, 0.16, 16, true)' in src and 'cyl(0.170, 0.186, 0.16, 16, true)' not in src, 'S9 角色小修：男式衬衫下摆外扩 0.186→0.176')
    pcode = '\n'.join(l for l in pjs.split('\n') if not l.strip().startswith('//'))
    chk(all(w0 not in pcode for w0 in ['腮红', '泪滴', '怒纹', 'blush', 'tear']), 'S10 行人代码无腮红/泪滴/怒纹（表情只靠五官与动作）')

    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1280, 'height': 800})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('file://' + os.path.join(D, HTML), timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(800)

        ZEXP = {'town': (12, 0.55), 'school': (6, 0.72), 'city': (10, 0.55)}
        ZC = {'town': 'T', 'school': 'K', 'city': 'C'}
        for zone in ['town', 'school', 'city']:
            await pg.evaluate("(z) => { if (__dao.World.cur() !== z) __dao.World.setZone(z); }", zone)
            await pg.wait_for_timeout(1600)
            l1 = await pg.evaluate(LIVE)
            s1 = await pg.evaluate(SNAP)
            await pg.wait_for_timeout(1700)
            l2 = await pg.evaluate(LIVE)
            s2 = await pg.evaluate(SNAP)
            ps = s1['peds']; qs = s2['peds']; Z = ZC[zone]; n = len(ps)
            chk(n == ZEXP[zone][0], '%s1 %s 行人数=%d (%d)' % (Z, zone, ZEXP[zone][0], n))
            chk(all(q['pedV'] == 49 and q['rig'] == 'joint49' for q in ps), '%s2 每人 ped.v=49 / rig=joint49' % Z)
            chk(all(q['legs'] == 2 and q['arms'] == 2 and q['head'] and q['knees'] == 2 and q['elbows'] == 2 and q['body'] for q in ps), '%s3 walk 接口完整：legs2/arms2/head/knees2/elbows2/body' % Z)
            chk(all(1.58 <= q['h'] <= 1.82 for q in ps), '%s4 站姿身高 1.58–1.82m（%.2f–%.2f）' % (Z, min(q['h'] for q in ps), max(q['h'] for q in ps)))
            chk(all(-0.03 <= q['lo'] - q['y'] <= 0.12 for q in ps), '%s5 脚底贴地（最低点−位置 %.3f…%.3f ∈ [−0.03,0.12]）' % (Z, min(q['lo'] - q['y'] for q in ps), max(q['lo'] - q['y'] for q in ps)))
            chk(all(q['meshes'] <= 24 for q in ps) and all(q['tris'] <= 4800 for q in ps), '%s6 合批预算：网格 %d–%d 个/人，三角面 %d–%d/人（≤24 / ≤4800）' % (Z, min(q['meshes'] for q in ps), max(q['meshes'] for q in ps), min(q['tris'] for q in ps), max(q['tris'] for q in ps)))
            # 实跑：1.7s 后膝/肘/躯干都在动
            alive = 0; dk = []
            for a, c in zip(l1, l2):
                d = max(abs(c['k0'] - a['k0']), abs(c['k1'] - a['k1']), abs(c['e0'] - a['e0']), abs(c['e1'] - a['e1']), abs(c['by'] - a['by']) * 50, abs(c['b0'] - a['b0']), abs(c['l0'] - a['l0']))
                dk.append(round(d, 3))
                if d > 0.02: alive += 1
            chk(alive >= n - 1, '%s7 实跑 1.7s 后关节/躯干在动：%d/%d（Δ=%s）' % (Z, alive, n, dk))
            # 朝向=移动方向
            moved = 0; face = 0
            for a, c in zip(ps, qs):
                dx = c['x'] - a['x']; dz = c['z'] - a['z']; dist = math.hypot(dx, dz)
                if dist < 0.05 or dist > 12: continue
                moved += 1
                if ((math.sin(a['ry']) * dx + math.cos(a['ry']) * dz) / dist) > 0.5: face += 1
            chk(moved > 0 and face >= moved - 1, '%s8 行走朝向=移动方向 %d/%d' % (Z, face, moved))

            # ---------- 步态采样 ----------
            smp = await pg.evaluate(SAMPLE, ZEXP[zone][1])
            rows = smp['rows']; N = len(rows)
            knee_max = max(max(r['k0'], r['k1']) for r in rows)
            knee_min = min(min(r['k0'], r['k1']) for r in rows)
            hip_rng = max(r['l0'] for r in rows) - min(r['l0'] for r in rows)
            arm_rng = max(r['a0'] for r in rows) - min(r['a0'] for r in rows)
            elb_min = min(min(r['e0'], r['e1']) for r in rows); elb_rng = max(max(r['e0'], r['e1']) for r in rows) - elb_min
            by_rng = max(r['by'] for r in rows) - min(r['by'] for r in rows)
            bx_min = min(r['bx'] for r in rows); bx_max = max(r['bx'] for r in rows)
            b0_max = max(abs(r['b0']) for r in rows)
            # 同侧反相：leg0 与 arm0 逐相位异号（|值|>0.05 的相位 ≥90%）
            opp = sum(1 for r in rows if abs(r['l0']) > 0.05 and r['l0'] * r['a0'] < 0); tot = sum(1 for r in rows if abs(r['l0']) > 0.05)
            # 落步前伸直：腿0 最大前摆（l0 最小）相位处膝屈 ≤ 0.25；腿0 最大后摆处膝屈（摆动腿屈膝时另一腿支撑微屈≤0.12）
            imin = min(range(N), key=lambda i: rows[i]['l0']); imax = max(range(N), key=lambda i: rows[i]['l0'])
            knee_at_front = rows[imin]['k0']; knee_stance = rows[imax]['k0']
            # 平滑：相邻相位（Δ=2π/24）关节变化上限
            sm_max = 0.0
            for i in range(N):
                j = (i + 1) % N
                for kk in ('l0', 'k0', 'e0', 'by', 'bx', 'b0'):
                    sm_max = max(sm_max, abs(rows[j][kk] - rows[i][kk]))
            chk(knee_max >= 0.45, '%s9 屈膝峰值 ≥0.45 rad（%.3f，相位峰值 %.2f rad 处）' % (Z, knee_max, rows[max(range(N), key=lambda i: max(rows[i]['k0'], rows[i]['k1']))]['ph']))
            chk(knee_min >= 0.0, '%s10 膝不反屈（最小 %.3f ≥ 0）' % (Z, knee_min))
            chk(knee_at_front <= 0.25, '%s11 落步前伸膝：腿0最大前摆处膝屈 %.3f ≤ 0.25' % (Z, knee_at_front))
            chk(knee_stance <= 0.20, '%s12 支撑腿近伸直：腿0最大后摆处膝屈 %.3f ≤ 0.20' % (Z, knee_stance))
            chk(hip_rng >= 0.9 and arm_rng >= 0.45, '%s13 髋摆幅度 %.3f rad（≥0.9）/ 臂摆 %.3f（≥0.45）' % (Z, hip_rng, arm_rng))
            chk(elb_min <= -0.55 and elb_rng >= 0.35, '%s14 肘屈：最大屈 %.3f rad（≤−0.55）/ 摆动幅度 %.3f（≥0.35）' % (Z, elb_min, elb_rng))
            chk(opp >= max(1, int(tot * 0.9)), '%s15 同侧手脚反相（左腿后摆↔左臂前摆）：%d/%d' % (Z, opp, tot))
            chk(by_rng >= 0.02 and by_rng <= 0.06, '%s16 躯干起伏（不连根跳）：%.4f m ∈ [0.02, 0.06]' % (Z, by_rng))
            chk(bx_min >= 0.03 and bx_max <= 0.15 and b0_max >= 0.07, '%s17 躯干前倾 %.3f–%.3f rad（≥0.03）/ 反向扭肩峰值 %.3f rad（≥0.07）' % (Z, bx_min, bx_max, b0_max))
            hx_neg = all(r['hx'] < 0 for r in rows)
            chk(hx_neg, '%s18 头部反向补偿稳住视线（head.x 恒 <0：%.3f…%.3f）' % (Z, min(r['hx'] for r in rows), max(r['hx'] for r in rows)))
            chk(sm_max <= 0.60, '%s19 步态相位连续无跳变：相邻相位最大变化 %.3f ≤ 0.60' % (Z, sm_max))
            idle = smp.get('idle')
            chk(idle is not None and idle['dBy'] > 0.002 and idle['dHy'] > 0.05 and idle['dB0'] > 0.01, '%s20 待机 pedIdle 动着：呼吸Δy=%.4f 转头Δ=%.3frad 重心Δ=%.3f' % (Z, idle['dBy'] if idle else 0, idle['dHy'] if idle else 0, idle['dB0'] if idle else 0))
            print('[%s] n=%d kneeMax=%.2f kneeAtFront=%.2f hipRng=%.2f elbMin=%.2f byRng=%.3f bx=%.3f..%.3f smMax=%.2f idle=%s' % (
                zone, n, knee_max, knee_at_front, hip_rng, elb_min, by_rng, bx_min, bx_max, sm_max,
                None if not idle else {k: round(v, 4) for k, v in idle.items()}))
        chk(len(errs) == 0, 'G 页面报错 0 (%d) %s' % (len(errs), errs[:2]))

    lines = []
    lines.append('v4.9 角色动作优化判据（%s）' % HTML)
    lines.append('静态 %d 项 + 运行时/步态 每场景 20 项 × 3' % 10)
    lines += ['  ' + x for x in ok]
    lines += ['  FAIL: ' + x for x in bad]
    lines.append('V49ACT|n=%d|pass=%d|fail=%d|%s' % (len(ok) + len(bad), len(ok), len(bad), 'PASS' if not bad else 'FAIL'))
    out = '\n'.join(lines)
    io.open(os.path.join(W, '判据_动作_v49.txt'), 'w', encoding='utf-8').write(out + '\n')
    print(out)
asyncio.run(main())