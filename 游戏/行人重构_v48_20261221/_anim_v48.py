# -*- coding: utf-8 -*-
# v4.4 动画存活判据：rig 刚体段合批后，动态节点（手臂/腿/头/躯干）仍独立可动，合出的 bake 网格随父节点一起动
import asyncio, json, sys
from playwright.async_api import async_playwright
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
JS1 = r"""() => {
  const out = { mons: [] };
  const inTree = (root, o) => { let p = o; while (p){ if (p === root) return true; p = p.parent; } return false; };
  const bakes = (root) => { const l = []; root.traverse(o => { if (o.isMesh && (o.name || '').indexOf('bake:') === 0) l.push(o); }); return l; };
  for (const m of __dao.monsters){
    const rig = m.rig, r = rig.root;
    const bk = bakes(r);
    const dynOk = ['body','head','armL','armR'].every(k => rig[k] && inTree(r, rig[k])) && ['legL','legR','foreL','foreR','canopy','lamp','umbrella','wings','tails'].every(k => !rig[k] || (rig[k].isObject3D ? inTree(r, rig[k]) : true));
    const parts = ['body','head','armL','armR','foreL','foreR','legL','legR','shinL','shinR','canopy','lamp','umbrella'];
    const snap = () => { const o = {}; for (const k of parts){ const p = rig[k]; if (p && p.rotation){ o[k+'.rx'] = p.rotation.x; o[k+'.rz'] = p.rotation.z; o[k+'.sy'] = p.scale.y; o[k+'.py'] = p.position.y; } } o['root.y'] = r.position.y; return o; };
    const st = { state: 'chase', phase: 0.4, seed: m.seed || 0.3, kind: m.kind, atkPhase: 0.2, speed: 3.0, t: 1.0 };
    for (let i = 0; i < 10; i++){ try { __dao.MonKit.animate(rig, 0.05, Object.assign({}, st, { t: 1.0, phase: 0.4 }), 1.0); } catch(e){} }
    const s1 = snap();
    let dynBake = null;
    for (const b of bk){ let p = b.parent, dyn = false; while (p && p !== r.parent){ if (parts.indexOf(parts.filter(k => rig[k] === p)[0]) >= 0){ dyn = true; break; } p = p.parent; } if (dyn){ dynBake = b; break; } }
    if (!dynBake && bk.length) dynBake = bk[0];
    r.updateMatrixWorld(true);
    const w1 = dynBake ? Array.from(dynBake.matrixWorld.elements).slice(12, 15) : null;
    for (let i = 0; i < 10; i++){ try { __dao.MonKit.animate(rig, 0.05, Object.assign({}, st, { t: 1.6, phase: 0.9 }), 1.6); } catch(e){} }
    const s2 = snap();
    r.updateMatrixWorld(true);
    const w2 = dynBake ? Array.from(dynBake.matrixWorld.elements).slice(12, 15) : null;
    let changed = 0; for (const k in s1){ if (Math.abs(s1[k] - s2[k]) > 1e-4) changed++; }
    const wch = (w1 && w2) ? Math.hypot(w1[0]-w2[0], w1[1]-w2[1], w1[2]-w2[2]) : -1;
    out.mons.push({ kind: m.kind, bake: bk.length, meshes: (()=>{ let n=0; r.traverse(o=>{ if(o.isMesh) n++; }); return n; })(), dynOk: dynOk, changed: changed, wch: +wch.toFixed(5) });
  }
  return out;
}"""
async def main():
    ok = []; bad = []
    def chk(c, tag):
        (ok if c else bad).append(tag)
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('file://' + D + '万象世界_v48.html', timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(1500)
        r = await pg.evaluate(JS1)
        for m in r['mons']:
            print('mon', m)
            chk(m['bake'] >= 1, 'M-bake %s 合批网格 %d 个（总网格 %d）' % (m['kind'], m['bake'], m['meshes']))
            chk(m['dynOk'], 'M-dyn %s 动态节点(臂/腿/头/躯干)仍在树上' % m['kind'])
            chk(m['changed'] >= 1, 'M-anim %s 两个时刻 %d 项姿态变化' % (m['kind'], m['changed']))
            chk(m['wch'] > 0.0, 'M-follow %s 合批网格随父节点位移 %.4f' % (m['kind'], m['wch']))
        # 进学校看学生 walk rig 的动态与合批
        await pg.evaluate("() => __dao.World.setZone('school')")
        await pg.wait_for_timeout(1500)
        r2 = await pg.evaluate("""() => {
          const sc = __dao.hero.parent, out = [];
          sc.traverse(o => { if (o.userData && o.userData.walk && out.length < 10){ const w = o.userData.walk; let n=0,b=0; o.traverse(c=>{ if(c.isMesh){ n++; if((c.name||'').indexOf('bake:')===0) b++; } });
            out.push({ n:n, bake:b, legs: !!(w.legs && w.legs[0] && w.legs[1]), arms: !!(w.arms && w.arms[0] && w.arms[1]), l0: w.legs && w.legs[0] ? +w.legs[0].rotation.x.toFixed(4) : null, a0: w.arms && w.arms[0] ? +w.arms[0].rotation.x.toFixed(4) : null }); } });
          return out;
        }""")
        print('school walk rigs', r2[:6])
        chk(len(r2) >= 1, 'L-found school 有 walk rig %d 个' % len(r2))
        if r2:
            chk(any(x['bake'] >= 1 for x in r2), 'L-bake 学生 rig 有合批网格 %s' % [x['bake'] for x in r2[:6]])
            chk(all(x['legs'] and x['arms'] for x in r2[:6]), 'L-dyn 学生腿/臂节点仍在')
            # 真实时间等待后腿/臂摆动是否在变
            await pg.wait_for_timeout(3500)
            r3 = await pg.evaluate("""() => {
              const sc = __dao.hero.parent, out = [];
              sc.traverse(o => { if (o.userData && o.userData.walk && out.length < 10){ const w = o.userData.walk; out.push({ l0: w.legs && w.legs[0] ? +w.legs[0].rotation.x.toFixed(4) : null, a0: w.arms && w.arms[0] ? +w.arms[0].rotation.x.toFixed(4) : null }); } });
              return out;
            }""")
            mov = sum(1 for a, c in zip(r2[:6], r3[:6]) if (a['l0'] is not None and c['l0'] is not None and abs(a['l0'] - c['l0']) > 1e-3) or (a['a0'] is not None and c['a0'] is not None and abs(a['a0'] - c['a0']) > 1e-3))
            print('walk moved', mov, 'of', len(r3[:6]))
            chk(mov >= 1, 'L-anim 学生迈腿/摆臂在动 %d/%d' % (mov, len(r3[:6])))
        # 学校：Story NPC 呼吸/转头 + 信物存在
        await pg.evaluate("() => __dao.World.setZone('school')")
        await pg.wait_for_timeout(1500)
        s1 = await pg.evaluate("""() => {
          const S = __dao.Story, o = { npcs: 0, bake: 0, hy: null, py: null, rel: 0, relBake: 0 };
          for (const a of S.npcs){ if (a.zi !== __dao.curZone()) continue; o.npcs++; let b=0; a.rig.root.traverse(c=>{ if(c.isMesh && (c.name||'').indexOf('bake:')===0) b++; }); if (b) o.bake++; if (o.hy === null){ o.hy = a.rig.head ? a.rig.head.rotation.y : null; o.py = a.rig.root.position.y; } }
          for (const r of S.relics){ if (r.zi !== __dao.curZone()) continue; o.rel++; const root = r.root || r; let b=0; if (root && root.traverse) root.traverse(c=>{ if(c.isMesh && (c.name||'').indexOf('bake:')===0) b++; }); if (b) o.relBake++; }
          return o;
        }""")
        print('rain story', s1)
        await pg.wait_for_timeout(3500)
        s2 = await pg.evaluate("""() => {
          const S = __dao.Story, o = { hy: null, py: null };
          for (const a of S.npcs){ if (a.zi !== __dao.curZone()) continue; o.hy = a.rig.head ? a.rig.head.rotation.y : null; o.py = a.rig.root.position.y; break; }
          return o;
        }""")
        print('rain story later', s2)
        chk(s1['npcs'] >= 1, 'S-npc 学校 Story NPC %d 个' % s1['npcs'])
        chk(s1['bake'] >= 1, 'S-bake Story NPC 有合批网格 %d/%d' % (s1['bake'], s1['npcs']))
        if s1['hy'] is not None and s2['hy'] is not None:
            chk(abs(s1['hy'] - s2['hy']) > 1e-3 or abs(s1['py'] - s2['py']) > 1e-4, 'S-anim NPC 转头/呼吸在动 hy %.3f→%.3f y %.3f→%.3f' % (s1['hy'], s2['hy'], s1['py'], s2['py']))
        chk(errs == [], 'G 页面报错 0 %s' % errs[:2])
        print('ANIM|n=%d|pass=%d|fail=%d|%s' % (len(ok) + len(bad), len(ok), len(bad), 'PASS' if not bad else 'FAIL|' + '; '.join(bad)))
        await b.close()
asyncio.run(main())
