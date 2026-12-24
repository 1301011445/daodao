# -*- coding: utf-8 -*-
# v5.0 灵兽/动物重构判据：静态（结构/贴地/尺寸/细节/材质/眼）+ 运行时（各场景实跑 合批网格/三角/动画在动/报错）
import asyncio, json, os, sys
from playwright.async_api import async_playwright
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
W = '/home/user/道/游戏/灵兽重构_v50_20261222/'
STATIC = r"""() => {
  const T = THREE, out = {};
  ['deer','rabbit','ox','sheep','chicken','dog','dragon'].forEach(function(k){
    const rig = __dao.Life._build[k](); rig.root.updateMatrixWorld(true);
    const b = new T.Box3().setFromObject(rig.root), sz = b.getSize(new T.Vector3());
    let meshes = 0, tris = 0, env = 0, eyes = 0, headCh = 0; const mats = new Set(), maps = new Set();
    rig.root.traverse(function(o){ if (o.isMesh){ meshes++; const g = o.geometry; tris += (g.index ? g.index.count : g.attributes.position.count) / 3;
      const m = o.material; if (m){ mats.add(m.uuid); if (m.map) maps.add(m.map.uuid); if (m.envMap) env++; if (m.color && m.color.getHex() === 0xf7f5ee) eyes++; } } });
    if (rig.head) headCh = rig.head.children.length;
    const keys = {};
    ['legs','neck','head','earL','earR','tail','wL','wR','legL','legR','segs'].forEach(function(kk){ if (rig[kk]) keys[kk] = Array.isArray(rig[kk]) ? rig[kk].length : 1; });
    out[k] = { h: +sz.y.toFixed(2), len: +sz.z.toFixed(2), wid: +sz.x.toFixed(2), minY: +b.min.y.toFixed(3), meshes: meshes, tris: Math.round(tris),
               mats: mats.size, maps: maps.size, env: env, eyes: eyes, headCh: headCh, keys: keys, kind: rig.kind };
  });
  return out;
}"""
SNAP = r"""() => {
  const scene = __dao.hero.parent, out = [];
  function vis(o){ while (o){ if (!o.visible) return false; o = o.parent; } return true; }
  scene.traverse(function(o){ if (o.userData && o.userData.anKind && vis(o)){
    let m = 0, t = 0, s = 0;
    o.traverse(function(c){ if (c.isMesh){ m++; const g = c.geometry; t += (g.index ? g.index.count : g.attributes.position.count) / 3; }
      if (c.isObject3D){ s += Math.abs(c.rotation.x) * 1.1 + Math.abs(c.rotation.z) * 1.3 + Math.abs(c.position.y) * 7.7 + Math.abs(c.rotation.y) * 0.7 + Math.abs(c.position.x) * 0.5; } });
    out.push({ k: o.userData.anKind, m: m, t: Math.round(t), s: +s.toFixed(3), vis: o.visible });
  } });
  return out;
}"""
ZKEYS = ['mountain', 'rain', 'stream', 'river', 'sea', 'sky', 'country', 'town', 'school', 'city', 'exotic', 'temple']

async def main():
    ok, bad = [], []
    def chk(cond, line):
        (ok if cond else bad).append(line)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1280, 'height': 800})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:240]))
        await pg.goto('file://' + D + '万象世界_v50.html', timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(1500)

        # ---------- 静态 S1–S42 ----------
        st = await pg.evaluate(STATIC)
        SPEC = {
            'deer':    dict(h=(1.4, 2.0),  tris=(4000, 16000), meshes=(40, 130), maps=1, need={'legs': 4, 'neck': 1, 'head': 1}),
            'rabbit':  dict(h=(0.50, 0.90), tris=(3000, 12000), meshes=(20, 80), maps=1, need={'head': 1, 'earL': 1, 'earR': 1}),
            'ox':      dict(h=(1.3, 2.0),  tris=(5000, 16000), meshes=(40, 130), maps=1, need={'legs': 4, 'head': 1, 'tail': 1}),
            'sheep':   dict(h=(1.0, 1.45), tris=(4000, 14000), meshes=(30, 100), maps=1, need={'legs': 4, 'head': 1}),
            'chicken': dict(h=(0.45, 0.75), tris=(2500, 10000), meshes=(25, 80), maps=1, need={'head': 1, 'wL': 1, 'wR': 1, 'legL': 1, 'legR': 1}),
            'dog':     dict(h=(0.80, 1.20), tris=(4000, 14000), meshes=(25, 90), maps=1, need={'legs': 4, 'head': 1, 'tail': 1}),
            'dragon':  dict(h=(0.8, 1.8),  tris=(8000, 18000), meshes=(60, 160), maps=2, need={'segs': 7, 'head': 1}, len=(4.2, 6.2)),
        }
        for k, sp in SPEC.items():
            s = st[k]; good = s['kind'] == k
            chk(good, 'S.%s 构造成功 kind=%s' % (k, s['kind']))
            kk = s['keys']
            keys_ok = all(kk.get(n) == v for n, v in sp['need'].items())
            chk(keys_ok, 'S.%s 接口字段 %s' % (k, json.dumps(kk)))
            if k == 'dragon':
                chk(1.5 <= s['minY'] <= 2.5, 'S.%s 悬浮高度 minY=%.3f (1.5..2.5)' % (k, s['minY']))
            else:
                chk(-0.04 <= s['minY'] <= 0.04, 'S.%s 贴地 minY=%.3f (-0.04..0.04)' % (k, s['minY']))
            chk(sp['h'][0] <= s['h'] <= sp['h'][1], 'S.%s 高度 h=%.2f (%.2f..%.2f)' % (k, s['h'], sp['h'][0], sp['h'][1]))
            if 'len' in sp:
                chk(sp['len'][0] <= s['len'] <= sp['len'][1], 'S.%s 长度 len=%.2f (%.2f..%.2f)' % (k, s['len'], sp['len'][0], sp['len'][1]))
            chk(sp['tris'][0] <= s['tris'] <= sp['tris'][1], 'S.%s 三角面 tris=%d (%d..%d)' % (k, s['tris'], sp['tris'][0], sp['tris'][1]))
            chk(sp['meshes'][0] <= s['meshes'] <= sp['meshes'][1], 'S.%s 网格(合批前) meshes=%d (%d..%d)' % (k, s['meshes'], sp['meshes'][0], sp['meshes'][1]))
            chk(s['mats'] >= 8, 'S.%s 材质分级 mats=%d (>=8)' % (k, s['mats']))
            chk(s['maps'] >= sp['maps'], 'S.%s 程序化贴图 maps=%d (>=%d)' % (k, s['maps'], sp['maps']))
            chk(s['env'] >= s['meshes'] * 0.8, 'S.%s 环境反射覆盖 env=%d/%d (>=80%%)' % (k, s['env'], s['meshes']))
            chk(s['eyes'] == 2, 'S.%s 眼白/虹膜高光眼 eyeWhites=%d (==2)' % (k, s['eyes']))
            chk(s['headCh'] >= (15 if k == 'dragon' else 8), 'S.%s 头部细节件 head.children=%d (>=%d)' % (k, s['headCh'], 15 if k == 'dragon' else 8))

        # ---------- 运行时 T：逐场景实跑 ----------
        seen_kinds = {}
        zone_rows = []
        total_err0 = len(errs)
        for z in ZKEYS:
            try:
                await pg.evaluate("(z) => { if (__dao.World.cur() !== z) __dao.World.setZone(z); }", z)
            except Exception as e:
                continue
            await pg.wait_for_timeout(2200)
            a = await pg.evaluate(SNAP)
            await pg.wait_for_timeout(750)
            b2 = await pg.evaluate(SNAP)
            if not a and not b2:
                continue
            rows = []
            for i in range(min(len(a), len(b2))):
                x, y = a[i], b2[i]
                if x['k'] != y['k']:
                    continue
                rows.append((x['k'], x['m'], x['t'], abs(y['s'] - x['s'])))
                seen_kinds.setdefault(x['k'], []).append((x['m'], x['t'], abs(y['s'] - x['s'])))
            zone_rows.append((z, rows))
        # T1 场景覆盖：7 种动物在三场景/十二场景里都真实出现
        for k in SPEC:
            chk(k in seen_kinds, 'T.%s 场景实跑出现 n=%d' % (k, len(seen_kinds.get(k, []))))
        MESHMAX = {'deer': 40, 'ox': 32, 'sheep': 32, 'rabbit': 32, 'chicken': 32, 'dog': 32, 'dragon': 56}
        for k, arr in seen_kinds.items():
            mm = max(v[0] for v in arr); tt = max(v[1] for v in arr); mv = max(v[2] for v in arr)
            chk(mm <= MESHMAX[k], 'T.%s 合批后网格 <=%d max=%d' % (k, MESHMAX[k], mm))
            chk(tt <= 18000, 'T.%s 三角面 <=18000 max=%d' % (k, tt))
            chk(mv >= 0.02, 'T.%s 动画在动 |Δs|=%.3f (>=0.02)' % (k, mv))
        chk(len(errs) == total_err0, 'T.报错 0 (now %d) %s' % (len(errs), errs[:1]))

        total = len(ok) + len(bad)
        line = 'V50BEAST|n=%d|pass=%d|fail=%d|%s' % (total, len(ok), len(bad), 'PASS' if not bad else 'FAIL')
        # 汇总行
        print('STATIC/JSON', json.dumps(st, ensure_ascii=False))
        print('ZONES', json.dumps([(z, [(r[0], r[1], r[2], round(r[3], 3)) for r in rows]) for z, rows in zone_rows], ensure_ascii=False))
        for l in ok:
            print('  ok   ' + l)
        for l in bad:
            print('  FAIL ' + l)
        print(line)
        io = open(W + '判据_灵兽_v50.txt', 'w', encoding='utf-8')
        io.write('\n'.join(ok + ['FAIL: ' + x for x in bad]) + '\n' + line + '\n'); io.close()
        await b.close()

asyncio.run(main())