# -*- coding: utf-8 -*-
# v4.7 车辆重构判据：静态结构（源码）＋运行时（城镇 6 车 / 城市 12 车的车轴/轮径/柔影/滚动与行进方向一致性/报错）
import asyncio, io, os, sys
from playwright.async_api import async_playwright
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏'
W = '/home/user/道/游戏/车辆重构_v47_20261221'
HTML = '万象世界_v47.html'

SNAP = r"""() => {
  const root = __dao.World.info(__dao.World.cur()).root;
  const out = [];
  root.children.forEach(o => {
    if (!o.isGroup || !o.userData || !o.userData.spin) return;
    const sp = o.userData.spin;
    const ry = o.rotation.y;
    const sh = o.children.filter(c => c.isMesh && c.material && c.material.transparent && c.material.map && c.material.map.isTexture);
    let merged = 0, left = 0;
    o.children.forEach(c => { if (c.isMesh) { if (c.material && c.material.transparent) left++; else merged++; } });
    out.push({ x:+o.position.x.toFixed(4), y:+o.position.y.toFixed(4), z:+o.position.z.toFixed(4), ry:+ry.toFixed(4), n:o.children.length,
      spinN: sp.length, r: o.userData.wheelR || 0,
      a: sp.map(g => +g.rotation.x.toFixed(5)),
      axN: sp.map(g => g.children.length),
      axMesh: sp.map(g => { let m = 0; g.traverse(c => { if (c.isMesh) m++; }); return m; }),
      axY: sp.map(g => +g.position.y.toFixed(4)), axZ: sp.map(g => +g.position.z.toFixed(4)), axX: sp.map(g => +g.position.x.toFixed(4)),
      sh: sh.length, shW: sh.length ? +sh[0].geometry.parameters.width.toFixed(2) : 0, shL: sh.length ? +sh[0].geometry.parameters.height.toFixed(2) : 0,
      shY: sh.length ? +sh[0].position.y.toFixed(4) : 0, shOp: sh.length ? +sh[0].material.opacity.toFixed(2) : 0,
      merged: merged, left: left, fx: Math.sin(ry), fz: Math.cos(ry) });
  });
  return out;
}"""

def wrap(a):
    import math
    while a > math.pi: a -= 2 * math.pi
    while a < -math.pi: a += 2 * math.pi
    return a

async def main():
    ok = []; bad = []
    def chk(c, tag):
        (ok if c else bad).append(tag)
    src = io.open(os.path.join(D, HTML), encoding='utf-8').read()
    # ---------- 静态 ----------
    chk('function carRoll(' in src, 'S1 carRoll 存在')
    chk('BoxGeometry(1.8,0.62,4.1)' not in src and 'CylinderGeometry(0.34,0.34,0.24,10)' not in src, 'S2 旧版低模盒车代码已移除')
    chk(('function carLowerShape(' in src) and ('function carCabinShape(' in src) and ('ExtrudeGeometry' in src), 'S3 两段式倒角挤出车身（下车身＋座舱）')
    chk('TorusGeometry(0.2725' in src and '0.212' in src and 'TorusGeometry(0.205' in src, 'S4 圆环胎＋大孔径轮辋（背板/唇圈/五辐）')
    chk('emissive:0xffd88a' in src and 'emissive:0xff2416' in src, 'S5 自发光大灯/贯穿尾灯')
    chk(('M.shadow' in src) and ('map:_shTx' in src) and ('PlaneGeometry(2.75, 5.1)' in src), 'S6 车底柔影（_shTx 渐变平面 2.75×5.1）')
    chk('userData.spin = [axF, axR]' in src and 'Bake.rigStatic(g, [axF, axR])' in src, 'S7 双车轴 Group 受 rigStatic 保护（可滚动）')
    chk('carRoll(c3.g, 0, dzc)' in src, 'S8 城镇车流按位移滚动车轮')
    chk('carRoll(c4.g, 0, rolled)' in src and 'carRoll(c4.g, dxc, 0)' in src, 'S9 城市 z 轴/x 轴车流按位移滚动车轮')
    chk('v4.7（车辆重构' in src, 'S10 标题为 v4.7（车辆重构…）')
    chk(('sp[i].rotation.x += a' in src) and ('fw / (g.userData.wheelR' in src) and ('dx * Math.sin(ry) + dz * Math.cos(ry)' in src), 'S11 滚动角=沿车头位移/轮径（朝 −z、±x 行进的车也正转）')

    line = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1280, 'height': 800})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('file://' + os.path.join(D, HTML), timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(800)

        # ---------- 城镇：6 车 ----------
        await pg.evaluate("() => { if (__dao.World.cur() !== 'town') __dao.World.setZone('town'); }")
        await pg.wait_for_timeout(600)
        s1 = await pg.evaluate(SNAP)
        chk(len(s1) == 6, 'T1 城镇车辆数=6 (%d)' % len(s1))
        chk(all(c['spinN'] == 2 and c['axN'] == [2, 2] for c in s1) if s1 else False, 'T2 每车 2 个车轴 Group、每轴 2 个轮网格（胎/辋）%s' % (str([c['axN'] for c in s1]) if len(s1) != 6 else ''))
        chk(all(abs(c['r'] - 0.335) < 1e-6 for c in s1) if s1 else False, 'T3 轮径 wheelR=0.335 (R)')
        chk(all(abs(c['axY'][0] - 0.335) < 0.01 and abs(c['axY'][1] - 0.335) < 0.01 and abs(abs(c['axZ'][0]) - 1.34) < 0.01 and abs(abs(c['axZ'][1]) - 1.34) < 0.01 and abs(c['axX'][0]) < 0.01 and abs(c['axX'][1]) < 0.01 for c in s1) if s1 else False, 'T4 前后轴位于车中心线 y=R、z=±1.34、x=0（左右各一轮合在轴组内）')
        chk(all(c['sh'] == 1 and c['shW'] == 2.75 and c['shL'] == 5.1 and 0.3 < c['shOp'] < 0.7 for c in s1) if s1 else False, 'T5 每车 1 张车底柔影平面 2.75×5.1，opacity=0.52')
        chk(all(c['merged'] + c['left'] >= 8 for c in s1) if s1 else False, 'T6 车身按材质合批：%s' % str([c['merged'] + c['left'] for c in s1]) if len(s1) == 6 else '')
        await pg.wait_for_timeout(1500)
        s2 = await pg.evaluate(SNAP)
        mov = 0; good = 0; flipped = 0; skipped = 0; det = []
        for a, c in zip(s1, s2):
            dz = c['z'] - a['z']; da = c['a'][0] - a['a'][0]
            if abs(dz) > 20: skipped += 1; continue          # 回绕
            if abs(dz) < 0.08: continue
            mov += 1
            exp = dz * a['fz'] / 0.335      # 沿车头方向的位移 / 轮径
            # 允许回绕后手动重置（轴角未累加）；只检查未回绕的
            if abs(da - exp) < 0.03 + 0.02 * abs(exp): good += 1
            else: det.append('car(z=%.1f) Δz=%.2f Δa=%.3f exp=%.3f' % (a['z'], dz, da, exp))
            # 车头朝行进方向
            if a['fz'] * dz > 0: flipped += 0 if False else 0
            if not (a['fz'] * dz > 0): det.append('HEAD? z=%.1f fz=%.2f Δz=%.2f' % (a['z'], a['fz'], dz))
        chk(mov >= 3 and good == mov, 'T7 城镇滚动车所有动着的车轮转角=位移/轮径 (%d/%d)' % (good, mov))
        chk(all(not d.startswith('HEAD') for d in det) and mov > 0, 'T8 城镇车头（本地 +z）始终指向行进方向')
        line.append('  [town] cars=%d children=%s moved=%d roll_ok=%d skipped_wrap=%d %s' % (len(s1), str([c['n'] for c in s1]), mov, good, skipped, '; '.join(det[:4])))
        line.append('  [town] sample %s' % ('{"x":%.2f,"z":%.2f,"ry":%.2f,"n":%d,"merged":%d,"shadow":%d,"a":%.2f}' % (s1[0]['x'], s1[0]['z'], s1[0]['ry'], s1[0]['n'], s1[0]['merged'], s1[0]['sh'], s1[2]['a'][0] - s1[0]['a'][0])))

        # ---------- 城市：12 车（8 z 轴 + 4 x 轴） ----------
        await pg.evaluate("() => __dao.World.setZone('city')")
        await pg.wait_for_timeout(700)
        c1 = await pg.evaluate(SNAP)
        chk(len(c1) == 12, 'C1 城市车辆数=12 (%d)' % len(c1))
        chk(all(c['spinN'] == 2 and c['axN'] == [2, 2] and c['sh'] == 1 for c in c1) if c1 else False, 'C2 城市 12 车均为双轴＋柔影结构')
        await pg.wait_for_timeout(1700)
        c2 = await pg.evaluate(SNAP)
        mov = 0; good = 0; still = 0; still_ok = 0; bad_head = 0; det = []; wrapn = 0
        for a, c in zip(c1, c2):
            dx = c['x'] - a['x']; dz = c['z'] - a['z']; da = c['a'][0] - a['a'][0]
            dist = (dx * dx + dz * dz) ** 0.5
            if dist > 15: wrapn += 1; continue               # 回绕
            if dist < 0.03:
                still += 1
                if abs(da) < 0.02: still_ok += 1
                else: det.append('STILL? x=%.1f z=%.1f Δa=%.3f' % (a['x'], a['z'], da))
                continue
            mov += 1
            fw = dx * a['fx'] + dz * a['fz']                 # 沿车头方向的位移分量
            if fw <= 0.03: bad_head += 1; det.append('HEAD? x=%.1f z=%.1f fw=%.2f' % (a['x'], a['z'], fw))
            exp = fw / 0.335
            if abs(da - exp) < 0.03 + 0.02 * abs(exp): good += 1
            else: det.append('ROLL? x=%.1f z=%.1f fw=%.2f Δa=%.3f exp=%.3f' % (a['x'], a['z'], fw, da, exp))
        chk(mov >= 6 and good == mov, 'C3 城市行进车滚动角=沿车头位移/轮径 (%d/%d)' % (good, mov))
        chk(bad_head == 0 and mov > 0, 'C4 城市车头（含 x 轴 ±90°）指向行进方向 (bad=%d)' % bad_head)
        chk(still == 0 or still_ok == still, 'C5 城市停住的车（等灯/跟停）车轮不空转 (%d/%d)' % (still_ok, still))
        line.append('  [city] cars=%d moved=%d roll_ok=%d still=%d still_ok=%d wrap=%d %s' % (len(c1), mov, good, still, still_ok, wrapn, '; '.join(det[:4])))
        chk(len(errs) == 0, 'G 页面报错 0 (%d) %s' % (len(errs), errs[:2]))
        await b.close()

    txt = '\n'.join(ok + ['FAIL: ' + x for x in bad]) + '\n' + '\n'.join(line) + '\n'
    io.open(os.path.join(W, '判据_车辆_v47.txt'), 'w', encoding='utf-8').write(txt)
    print(txt)
    print('V47CAR|n=%d|pass=%d|fail=%d|%s' % (len(ok) + len(bad), len(ok), len(bad), 'PASS' if not bad else 'FAIL'))
    with io.open(os.path.join(W, '判据_车辆_v47.txt'), 'a', encoding='utf-8') as f:
        f.write('V47CAR|n=%d|pass=%d|fail=%d|%s\n' % (len(ok) + len(bad), len(ok), len(bad), 'PASS' if not bad else 'FAIL'))

asyncio.run(main())