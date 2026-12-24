# -*- coding: utf-8 -*-
# v4.8 行人重构判据：静态结构（源码）＋运行时（城镇 12 / 学校 6 / 城市 10 名行人）：
#   手办质感构件（Lathe 躯干/百褶裙、圆领/立领/门襟/纽扣/腰带、眼白+虹膜贴图+上睑线+眉+唇、椭球发绺/球面刘海片、掌指、短袜皮鞋）
#   贴图与 PBR（map + anisotropy 8 + sRGB + envMap）、接口（userData.walk / ped.v=48）、身高/脚底贴地、面数/网格预算、走路朝向与移动方向一致、报错 0
import asyncio, io, os, sys, math
from playwright.async_api import async_playwright
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏'
W = '/home/user/道/游戏/行人重构_v48_20261221'
HTML = '万象世界_v48.html'

SNAP = r"""() => {
  const W = __dao.World, cur = W.cur(), root = W.info(cur).root, out = [];
  root.children.forEach(function(o){
    if (!(o.isGroup && o.userData && o.userData.walk)) return;
    const w = o.userData.walk, ped = o.userData.ped || {};
    // 身高/贴地按站姿（四肢 rotation 归零）量，避免摆臂迈步让包围盒缩水
    const sv = w.legs.map(function(g){ return g.rotation.x; }).concat(w.arms.map(function(g){ return g.rotation.x; }));
    w.legs.forEach(function(g){ g.rotation.x = 0; }); w.arms.forEach(function(g){ g.rotation.x = 0; });
    o.updateMatrixWorld(true);
    const bb = new THREE.Box3().setFromObject(o);
    w.legs.forEach(function(g, i){ g.rotation.x = sv[i]; }); w.arms.forEach(function(g, i){ g.rotation.x = sv[2 + i]; });
    o.updateMatrixWorld(true);
    let meshes = 0, tris = 0, verts = 0, maps = 0, anis8 = 0, srgb = 0, env = 0, noMapMat = 0;
    const mats = {}, geos = {};
    o.traverse(function(c){
      if (!c.isMesh) return;
      meshes++; const g = c.geometry; geos[g.type] = (geos[g.type] || 0) + 1;
      tris += Math.round((g.index ? g.index.count : g.attributes.position.count) / 3);
      verts += g.attributes.position.count;
      const m = c.material; if (!m) return;
      if (!mats[m.uuid]){ mats[m.uuid] = 1;
        if (m.map){ maps++; if (m.map.anisotropy === 8) anis8++; if (m.map.colorSpace === THREE.SRGBColorSpace) srgb++; }
        else noMapMat++;
        if (m.envMap && m.envMapIntensity > 0) env++;
      }
    });
    out.push({ x:+o.position.x.toFixed(3), y:+o.position.y.toFixed(3), z:+o.position.z.toFixed(3), ry:+o.rotation.y.toFixed(4), sx:+o.scale.x.toFixed(3),
      meshes, tris, verts, w:+(bb.max.x-bb.min.x).toFixed(2), h:+(bb.max.y-bb.min.y).toFixed(2), lo:+bb.min.y.toFixed(3),
      matN: Object.keys(mats).length, maps, anis8, srgb, env, noMapMat, geos,
      pedV: ped.v || 0, fem: !!ped.fem, hair: ped.hair, v: 48,
      legs: w.legs.length, arms: w.arms.length, head: !!w.head,
      lrx: w.legs.map(function(g){ return g.rotation.x; }), arx: w.arms.map(function(g){ return g.rotation.x; }),
      legMesh: w.legs.map(function(g){ var n = 0; g.traverse(function(c){ if (c.isMesh) n++; }); return n; }),
      armMesh: w.arms.map(function(g){ var n = 0; g.traverse(function(c){ if (c.isMesh) n++; }); return n; })
    });
  });
  return { cur, peds: out };
}"""

async def main():
    ok = []; bad = []
    def chk(c, tag):
        (ok if c else bad).append(tag)
    src = io.open(os.path.join(D, HTML), encoding='utf-8').read()
    # ---------- 静态 ----------
    chk('userData.ped = { v: 48' in src, 'S1 每个行人挂 userData.ped.v = 48')
    chk('// v2.9 人物形象 v2' not in src, 'S2 旧版低模行人段（v2.9 人物形象 v2，18 件块状小人）已移除')
    chk(('lathe(prof, 16)' in src) and ('lathe([[0.252,0.568]' in src), 'S3 Lathe 车削躯干（自下而上轮廓×z 压扁）＋百褶裙车削裙身')
    chk(('pedTex(\'cloth\'' in src) and ('pedTex(\'pleat\'' in src) and ('pedTex(\'hair\'' in src) and ('pedTex(\'skin\'' in src) and ('pedTex(\'leather\'' in src) and ('iris(\'iris0\'' in src) and ('iris(\'iris1\'' in src), 'S4 程序化贴图齐备：cloth/pleat/hair/skin/leather/iris0/iris1')
    chk(('t.anisotropy = 8' in src) and ('G.SRGBColorSpace' in src), 'S5 贴图 anisotropy=8 + sRGB 色彩空间')
    chk(('m.envMap = pedEnvTex()' in src) and ('envMapIntensity' in src), 'S6 全部行人材质挂 envMap（等距圆柱环境贴图）')
    chk(('function pedShade(' in src) and ('Math.PI / 2' in src or 'Math.PI/2' in src), 'S7 pedShade 派生深色件（门襟/领/腰带）同色系')
    chk(('function fringe(' in src) and ('hairStyle' in src), 'S8 球面刘海片 + 发型分支（女 3 式 / 男 2 式）')
    chk(('sph(1, 6, 4), mHair' in src) or ('CapsuleGeometry' in src), 'S9 发束/马尾/盘发/长直发 由椭球与胶囊构成（无圆柱方端头）')
    chk(('v4.8（行人重构' in src), 'S10 标题为 v4.8（行人重构…）')
    chk(('pedFaceZ' in src) and ('CircleGeometry(0.0102' in src) and ('TorusGeometry(0.0196' in src), 'S11 五官：脸面函数贴装虹膜（Circle 贴图）+ 上睑线（半环）')
    chk(('mSock' in src) and ('玛丽珍' in src) and ('cyl(0.048, 0.048, 0.020' in src), 'S12 女式短袜＋玛丽珍搭扣带＋椭圆鞋底（无方板鞋底）')
    pjs = io.open(os.path.join(W, '_ped_v48.js'), encoding='utf-8').read()
    pcode = '\n'.join(l for l in pjs.split('\n') if not l.strip().startswith('//'))
    neg = 0
    for w0 in ['腮红', '泪滴', '怒纹', 'blush', 'tear']:
        if w0 in pcode: neg += 1
    chk(neg == 0, 'S13 行人代码（去注释）无腮红/泪滴/怒纹等贴片：表情只靠五官与动作 (%d)' % neg)

    line = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1280, 'height': 800})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('file://' + os.path.join(D, HTML), timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(800)

        ZEXP = {'town': 12, 'school': 6, 'city': 10}
        ZCOND = {'town': 'T', 'school': 'K', 'city': 'C'}
        for zone in ['town', 'school', 'city']:
            await pg.evaluate("(z) => { if (__dao.World.cur() !== z) __dao.World.setZone(z); }", zone)
            await pg.wait_for_timeout(1600)
            s1 = await pg.evaluate(SNAP)
            await pg.wait_for_timeout(1700)
            s2 = await pg.evaluate(SNAP)
            ps = s1['peds']; qs = s2['peds']; Z = ZCOND[zone]
            n = len(ps)
            chk(n == ZEXP[zone], '%s1 %s 行人数=%d (%d)' % (Z, zone, ZEXP[zone], n))
            chk(all(q['pedV'] == 48 for q in ps), '%s2 每人 userData.ped.v=48' % Z)
            chk(all(q['legs'] == 2 and q['arms'] == 2 and q['head'] for q in ps), '%s3 walk 接口完整（legs 2 / arms 2 / head）' % Z)
            chk(all(min(q['legMesh']) >= 2 and min(q['armMesh']) >= 2 for q in ps), '%s4 腿/臂各为独立动态组且按材质合批（legMesh=%s armMesh=%s，每侧 ≥2 件：皮肤/裤袜+鞋、袖+袖口/前臂+手）' % (Z, sorted(set(min(q['legMesh']) for q in ps)), sorted(set(min(q['armMesh']) for q in ps))) if n else '%s4'%Z)
            chk(all(1.58 <= q['h'] <= 1.82 for q in ps), '%s5 站姿身高 1.58–1.82m（%s）' % (Z, '%.2f–%.2f' % (min(q['h'] for q in ps), max(q['h'] for q in ps))) if n else '%s5'%Z)
            chk(all(-0.03 <= q['lo'] - q['y'] <= 0.12 for q in ps), '%s6 脚底贴地（最低点 − 位置 ∈ [−0.03, 0.12]：%s）' % (Z, '%.3f…%.3f' % (min(q['lo'] - q['y'] for q in ps), max(q['lo'] - q['y'] for q in ps)) if n else '') if n else '%s6'%Z)
            chk(all(q['meshes'] <= 22 for q in ps) and all(q['tris'] <= 4600 for q in ps), '%s7 合批后面数预算：网格 %d–%d 个/人，三角面 %d–%d/人（≤22 / ≤4600）' % (Z, min(q['meshes'] for q in ps), max(q['meshes'] for q in ps), min(q['tris'] for q in ps), max(q['tris'] for q in ps)) if n else '%s7'%Z)
            chk(all(q['maps'] >= 5 and q['anis8'] == q['maps'] and q['srgb'] == q['maps'] for q in ps), '%s8 每人带贴图材质 ≥5 且全部 anisotropy=8 / sRGB（maps=%s）' % (Z, sorted(set(q['maps'] for q in ps))))
            chk(all(q['env'] == q['matN'] for q in ps), '%s9 每人全部材质均挂 envMap（env=%s matN=%s）' % (Z, sorted(set(q['env'] for q in ps)), sorted(set(q['matN'] for q in ps))))
            chk(all(q['noMapMat'] == 2 for q in ps), '%s10 无贴图纯色材质仅 2 种（眼白＋唇）：%s' % (Z, sorted(set(q['noMapMat'] for q in ps))))
            chk(all(q['verts'] >= 1800 for q in ps), '%s11 每人顶点数 ≥1800（手办级细节密度：%d–%d）' % (Z, min(q['verts'] for q in ps), max(q['verts'] for q in ps)) if n else '%s11'%Z)
            chk(all(q['geos'].get('ConeGeometry', 0) == 0 and q['geos'].get('OctahedronGeometry', 0) == 0 and q['geos'].get('TetrahedronGeometry', 0) == 0 for q in ps), '%s12 无锥/八面体/四面体等低模块（旧版块状零件已清零）' % Z)
            # 动画：1.7s 后四肢相位必须变化；非停步者位置要变化且朝向≈移动方向
            moved = 0; face_ok = 0; anim_ok = 0; det = []; dphs = []
            for a, c in zip(ps, qs):
                dphase = max(abs(c['lrx'][0] - a['lrx'][0]), abs(c['lrx'][1] - a['lrx'][1]), abs(c['arx'][0] - a['arx'][0]), abs(c['arx'][1] - a['arx'][1]))
                dphs.append(round(dphase, 3))
                if dphase > 0.008: anim_ok += 1
                dx = c['x'] - a['x']; dz = c['z'] - a['z']; dist = math.hypot(dx, dz)
                if dist > 12: continue                        # 回绕/换位
                if dist < 0.05: continue
                moved += 1
                fx = math.sin(a['ry']); fz = math.cos(a['ry'])
                dot = (fx * dx + fz * dz) / dist
                if dot > 0.5: face_ok += 1
                else: det.append('(x=%.1f z=%.1f ry=%.2f dot=%.2f)' % (a['x'], a['z'], a['ry'], dot))
            chk(anim_ok >= n - 1, '%s13 走摆动画存活：1.7s 后四肢 rotation 相位变化 %d/%d（Δ=%s）' % (Z, anim_ok, n, dphs))
            if zone == 'school':
                chk(moved >= 4, '%s14 学校椭圆轨道行走：%d 人位移>' % (Z, moved))
                chk(face_ok >= moved - 0, '%s15 学校行人朝向=轨道切线（面向行进方向）%d/%d %s' % (Z, face_ok, moved, ' '.join(det[:3])))
            else:
                chk(moved >= n - 2 and face_ok == moved, '%s14 行走朝向=移动方向（面向行进方向，不背行）%d/%d %s' % (Z, face_ok, moved, ' '.join(det[:3])))
                chk(all(abs(abs(a['ry'] % (2 * math.pi)) - 0) < 0.05 or abs(abs(a['ry']) - math.pi) < 0.05 or abs(abs(a['ry']) - math.pi / 2) < 0.05 for a in ps), '%s15 朝向角为 0/π/±π/2 四向（沿街/过街）' % Z)
            fems = sum(1 for q in ps if q['fem'])
            line.append('  [%s] n=%d fem=%d meshes=%d–%d tris=%d–%d(Σ%d) h=%.2f–%.2f lo-y=%.3f–%.3f mats=%d maps=%d' % (
                zone, n, fems, min(q['meshes'] for q in ps), max(q['meshes'] for q in ps), min(q['tris'] for q in ps), max(q['tris'] for q in ps),
                sum(q['tris'] for q in ps), min(q['h'] for q in ps), max(q['h'] for q in ps), min(q['lo'] - q['y'] for q in ps), max(q['lo'] - q['y'] for q in ps), ps[0]['matN'], ps[0]['maps']))
        chk(len(errs) == 0, 'G 页面报错 0 (%d) %s' % (len(errs), errs[:2]))
        await b.close()

    txt = '\n'.join(ok + ['FAIL: ' + x for x in bad]) + '\n' + '\n'.join(line) + '\n'
    io.open(os.path.join(W, '判据_行人_v48.txt'), 'w', encoding='utf-8').write(txt)
    print(txt)
    print('V48PED|n=%d|pass=%d|fail=%d|%s' % (len(ok) + len(bad), len(ok), len(bad), 'PASS' if not bad else 'FAIL'))
    with io.open(os.path.join(W, '判据_行人_v48.txt'), 'a', encoding='utf-8') as f:
        f.write('V48PED|n=%d|pass=%d|fail=%d|%s\n' % (len(ok) + len(bad), len(ok), len(bad), 'PASS' if not bad else 'FAIL'))

asyncio.run(main())