# -*- coding: utf-8 -*-
# v3.5 物种被动 v1.5 截图：精灵光环 / 魔法师护盾 / 仙人赐福 / 龙吐息 / 鹿逃 / 兔逃
# 场景树木每局随机摆放，取景用 __autoView 射线避挡（优先正面，被挡则换机位）
import asyncio, os
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw, ImageFont

D = '/home/user/Doubao/chats/38460479976583170/道副本游戏'
SH = os.path.join(D, 'shots')

HELP = r'''
window.__place = function(px, pz, yaw, pitch){
  var P = __dao.player, L = __dao.look, C = __dao.cam;
  P.x = px; P.z = pz; P.speed = 0; P.jy = 0; P.vy = 0; P.ride = false;
  L.yaw = yaw; L.pitch = pitch;
  var cy = 2.55 + pitch * 2.6;
  C.position.set(px - Math.sin(yaw) * 5.4, cy, pz - Math.cos(yaw) * 5.4);
  C.lookAt(px + Math.sin(yaw) * 3.0, 1.25, pz + Math.cos(yaw) * 3.0);
};
window.__autoView = function(zoneIdx, px, pz, pitch, prefYaws, extra){
  var Z = __dao.World.info(zoneIdx).root;
  var li = __dao.Life.zombies(zoneIdx) || [];
  var skipRoots = li.map(function(o){ return o.rig && o.rig.root; }).filter(Boolean);
  var RC = new THREE.Raycaster();
  function blockedBy(cam, tgt, margin){
    var dir = new THREE.Vector3(tgt[0] - cam[0], tgt[1] - cam[1], tgt[2] - cam[2]);
    var dist = dir.length(); dir.normalize();
    RC.set(new THREE.Vector3(cam[0], cam[1], cam[2]), dir); RC.near = 0.25; RC.far = dist - margin;
    var hits = RC.intersectObject(Z, true);
    for (var i = 0; i < hits.length; i++){
      var o = hits[i].object, m = o.material;
      if (!o.visible || o.isSprite || o.isPoints || o.isLine) continue;
      if (Array.isArray(m)) m = m[0];
      if (!m || m.transparent || m.opacity < 0.9) continue;
      var skip = false;
      for (var j = 0; j < skipRoots.length && !skip; j++){ var p = o; while (p){ if (p === skipRoots[j]){ skip = true; break; } p = p.parent; } }
      if (skip) continue;
      return hits[i].distance;
    }
    return -1;
  }
  function test(yaw){
    var fx = Math.sin(yaw), fz = Math.cos(yaw), rx = fz, rz = -fx;
    var cam = [px - fx * 5.4, 2.55 + pitch * 2.6, pz - fz * 5.4];
    var pts = [[px, 1.15, pz, 0.45],
               [px + fx * 2.0, 1.35, pz + fz * 2.0, 0.4],
               [px + fx * 4.0 + rx * 1.6, 1.3, pz + fz * 4.0 + rz * 1.6, 0.4],
               [px + fx * 4.0 - rx * 1.6, 1.3, pz + fz * 4.0 - rz * 1.6, 0.4],
               [px + fx * 2.6, 2.2, pz + fz * 2.6, 0.4],
               [px + fx * 6.0, 1.5, pz + fz * 6.0, 0.4]];
    for (var i = 0; i < pts.length; i++){ if (blockedBy(cam, pts[i], pts[i][3]) >= 0) return false; }
    if (extra) for (var k = 0; k < extra.length; k++){ if (blockedBy(cam, extra[k], 0.35) >= 0) return false; }
    return true;
  }
  var order = prefYaws.concat([Math.PI, Math.PI * 0.75, Math.PI * 0.5, Math.PI * 0.25, 0, -Math.PI * 0.25, -Math.PI * 0.5, -Math.PI * 0.75]);
  for (var i = 0; i < order.length; i++){
    if (test(order[i])){ __place(px, pz, order[i], pitch); return order[i]; }
  }
  __place(px, pz, prefYaws[0], pitch); return null;
};
0;
'''


HELP2 = r'''
window.__close = function(px, pz, yaw, ca, cd, cy, ly){
  var P = __dao.player, L = __dao.look;
  P.x = px; P.z = pz; P.speed = 0; P.jy = 0; P.vy = 0; P.ride = false;
  L.yaw = yaw; L.pitch = 0.05;
  window.__closeup = -cd; window.__closeupYaw = ca; window.__closeupY = cy; window.__closeupLY = ly;
};
window.__hideHero = function(){ var m = __dao.sprite.material; m.transparent = true; m.opacity = 0; m.visible = false; m.needsUpdate = true; __dao.hero.scale.set(0.001, 0.001, 0.001); };
// 在候选偏角里挑一个让主体落在 wantX/wantY 的，并检查 extra 点都在画面安全区
window.__frame = function(px, pz, yawFace, subj, caList, cd, cy, ly, wantX, wantY, extra){
  var cam = __dao.cam, fx = Math.sin(yawFace), fz = Math.cos(yawFace);
  var best = null, bestErr = 1e9;
  for (var i = 0; i < caList.length; i++){
    var ca = caList[i], c = Math.cos(ca), s = Math.sin(ca);
    var rfx = fx * c - fz * s, rfz = fx * s + fz * c;
    cam.position.set(px - rfx * cd, cy, pz - rfz * cd);
    cam.lookAt(px, ly, pz); cam.updateMatrixWorld(true); cam.updateProjectionMatrix();
    var v = new THREE.Vector3(subj[0], subj[1], subj[2]).project(cam);
    var sx = (v.x * 0.5 + 0.5) * 1000, sy = (1 - (v.y * 0.5 + 0.5)) * 760;
    var err = Math.hypot(sx - wantX, sy - wantY), ok = (v.z < 1 && sx > 130 && sx < 920 && sy > 135 && sy < 630);
    if (ok && extra) for (var k = 0; k < extra.length; k++){
      var e = extra[k], vv = new THREE.Vector3(e[0], e[1], e[2]).project(cam);
      var ex = (vv.x * 0.5 + 0.5) * 1000, ey = (1 - (vv.y * 0.5 + 0.5)) * 760;
      if (vv.z > 1 || ex < 110 || ex > 930 || ey < 105 || ey > 640) { ok = false; break; }
    }
    if (ok && err < bestErr){ bestErr = err; best = { ca: ca, sx: +sx.toFixed(0), sy: +sy.toFixed(0) }; }
  }
  if (!best) best = { ca: caList[Math.floor(caList.length / 2)], sx: -1, sy: -1 };
  __close(px, pz, yawFace, best.ca, cd, cy, ly);
  return best;
};
0;
'''

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium',
            args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1000, 'height': 760})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.goto('file://' + os.path.join(D, '万象世界_v36.html'), timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.Life && window.__dao.Life.cfg', timeout=90000)
        await pg.wait_for_timeout(1200)
        await pg.evaluate(HELP)
        await pg.evaluate(HELP2)

        async def goto_zone(name, idx):
            await pg.evaluate('(k) => { window.__closeup = 0; __dao.setZone(k); }', name)
            await pg.wait_for_function('(i) => !!(__dao.World.info(i) && __dao.World.info(i).root)', arg=idx, timeout=120000)
            await pg.wait_for_timeout(1500)

        async def snap(fn, wait=40):
            await pg.wait_for_timeout(wait)
            await pg.screenshot(path=os.path.join(SH, fn))
            print('shot', fn, flush=True)

        CAL = '[-0.6,-0.5,-0.4,-0.3,-0.2,-0.1,0,0.1,0.2,0.3,0.4,0.5,0.6]'

        # ---- 1. 山野：精灵 · 施法抬手（治愈中双臂前举）----
        await goto_zone('mountain', 1)
        r = await pg.evaluate("""() => {
            var li = __dao.Life.zombies(1), e = li.filter(function(o){ return o.k === 'elf'; })[0];
            var P = __dao.pstat; P.dead = false; P.inv = 0; P.regenT = 0; P.shieldT = 0; P.hp = 70; __dao.Life.shieldBreak();
            var rp = e.rig.root.position;
            __place(rp.x, rp.z + 2.2, Math.PI, 0.08);
            var t = 1000, ok = false;
            for (var i = 0; i < 120 && !ok; i++){ t += 0.05; __dao.Life.update(0.05, t, 1); if (e.pv.on > 0 && e.rig.armL.rotation.x < -1.15) ok = true; }
            rp = e.rig.root.position;
            var px = rp.x + 0.25, pz = rp.z + 2.15;
            var yawFace = Math.atan2(rp.x - px, rp.z - pz);
            __hideHero();
            var fr = __frame(px, pz, yawFace, [rp.x, rp.y + 0.85, rp.z], [-0.6,-0.5,-0.4,-0.3,-0.2,-0.1,0,0.1,0.2,0.3,0.4,0.5,0.6], 1.8, 1.50, 1.08, 600, 355,
                             [[rp.x, rp.y + 1.62, rp.z], [rp.x, 0.10, rp.z]]);
            return { ok: ok, on: +e.pv.on.toFixed(2), armL: +e.rig.armL.rotation.x.toFixed(2), armR: +e.rig.armR.rotation.x.toFixed(2), ringOp: +e.pv.ring.material.opacity.toFixed(2), fr: fr };
        }""")
        print('elf', r, flush=True)
        await snap('_v36_elf_cast.png', 45)

        # ---- 2. 山野：仙人 · 御剑前倾加速 + 光尾 ----
        r = await pg.evaluate("""() => {
            var li = __dao.Life.zombies(1), im = li.filter(function(o){ return o.k === 'immortal'; })[0];
            var P = __dao.pstat; P.dead = false; P.inv = 0; P.regenT = 0; P.shieldT = 0; P.hp = 100; __dao.Life.shieldBreak();
            im.pv.armed = false; im.pv.rearmR = 999;        // 取证期间不触发赐福光点，避免前景大光斑
            im.pv.dashT = 0; im.pv.dashCD = 0.01; im.pv.dashes = 0;
            var t = 1100;
            for (var i = 0; i < 4; i++){ t += 0.05; __dao.Life.update(0.05, t, 1); }
            for (var j = 0; j < 12; j++){ t += 0.05; __dao.Life.update(0.05, t, 1); }
            var rp = im.rig.root.position;
            var px = rp.x + 2.3, pz = rp.z + 2.4;
            var yawFace = Math.atan2(rp.x - px, rp.z - pz);
            __hideHero();
            __close(px, pz, yawFace, -0.18, 2.8, 2.60, 2.55); var fr = { ca: -0.18 };
            var st = __dao.Life.fx().filter(function(q){ return q.kind === 'streak'; });
            return { dashes: im.pv.dashes, dashT: +im.pv.dashT.toFixed(2), rx: +im.rig.root.rotation.x.toFixed(3), streaks: st.length, ry: +rp.y.toFixed(2), fr: fr };
        }""")
        print('immortal', r, flush=True)
        await snap('_v36_immortal_dash.png', 35)

        # ---- 3. 山野：鹿 · 低头吃草（相机绕到鹿前右 54° 看低头侧面）----
        r = await pg.evaluate("""() => {
            var li = __dao.Life.zombies(1), d = li.filter(function(o){ return o.k === 'deer'; })[0];
            var P = __dao.pstat; P.dead = false; __dao.Life.shieldBreak();
            d.pv.st = 'calm'; d.pv.t = 0; d.pv.grazeT = 0; d.pv.grazeCD = 0.01;
            var rp = d.rig.root.position;
            __place(rp.x + 22, rp.z, 0, 0);
            var t = 1200, on = false, steps = 0;
            for (var i = 0; i < 40 && !on; i++){ t += 0.05; __dao.Life.update(0.05, t, 1); steps++; if (d.pv.grazeT > 0) on = true; }
            for (var j = 0; j < 22; j++){ t += 0.05; __dao.Life.update(0.05, t, 1); }
            rp = d.rig.root.position;
            var ry = d.rig.root.rotation.y, a = ry + 0.95;
            var px = rp.x + Math.sin(a) * 2.80, pz = rp.z + Math.cos(a) * 2.80;
            var yawFace = Math.atan2(rp.x - px, rp.z - pz);
            __hideHero();
            var fr = __frame(px, pz, yawFace, [rp.x, rp.y + 0.55, rp.z], [-0.3,-0.2,-0.1,0,0.1,0.2,0.3], 1.05, 0.98, 0.88, 600, 350,
                             [[rp.x, rp.y + 1.20, rp.z], [rp.x, 0.03, rp.z]]);
            return { on: on, grazeT: +d.pv.grazeT.toFixed(2), neck: +d.rig.neck.rotation.x.toFixed(2), head: +d.rig.head.rotation.x.toFixed(2), st: d.pv.st, ry: +ry.toFixed(2), fr: fr };
        }""")
        print('deer', r, flush=True)
        await snap('_v36_deer_graze.png', 35)

        # ---- 4. 河流：魔法师 · 火球投掷 ----
        await goto_zone('river', 3)
        r = await pg.evaluate("""() => {
            var li = __dao.Life.zombies(3), m = li.filter(function(o){ return o.k === 'mage'; })[0];
            var P = __dao.pstat; P.dead = false; P.inv = 0; P.regenT = 0; P.shieldT = 0; P.hp = 100; __dao.Life.shieldBreak();
            var rp0 = m.rig.root.position;
            __place(rp0.x + 22, rp0.z, 0, 0);
            m.pv.cd = 999; m.pv.flash = 0;
            m.pv.thCD = 0.01; m.pv.thT = 0; m.pv.thFired = 0; m.pv.throws = 0;
            var t = 1300, fired = false;
            for (var i = 0; i < 120; i++){
                t += 0.02; __dao.Life.update(0.02, t, 3);
                if (m.pv.thFired && m.pv.thT >= 0.93){ fired = true; break; }
            }
            m.sp = 0.02;                                   // 取证时冻住巡游，避免走位偏移
            rp0 = m.rig.root.position;
            var orbW = new THREE.Vector3(); m.rig.orb.getWorldPosition(orbW);
            var fs = __dao.Life.fx().filter(function(q){ return q.kind === 'mfire'; });
            var fb = fs.length ? fs[fs.length - 1] : null;
            // 站到让火球飞向画面右侧的机位：屏幕右向 = (-cos yaw, sin yaw) 对准火球方向
            var bdx = fb ? (fb.x - orbW.x) : 1, bdz = fb ? (fb.z - orbW.z) : 0, bl = Math.hypot(bdx, bdz) || 1;
            bdx /= bl; bdz /= bl;
            var yawFace = Math.atan2(bdz, -bdx);
            var px = rp0.x - Math.sin(yawFace) * 1.45, pz = rp0.z - Math.cos(yawFace) * 1.45;
            __hideHero();
            var ex = [[rp0.x, 1.88, rp0.z], [rp0.x, 0.05, rp0.z], [orbW.x, orbW.y, orbW.z]];
            if (fb) ex.push([fb.x, fb.y, fb.z]);
            var fr = __frame(px, pz, yawFace, [rp0.x, 1.00, rp0.z], [-0.2,-0.1,0,0.1,0.2,0.3], 2.5, 1.55, 1.22, 470, 395, ex);
            return { fired: fired, throws: m.pv.throws, thT: +m.pv.thT.toFixed(2), armR: +m.rig.armR.rotation.x.toFixed(2), fireballs: fs.length, fb: fb ? [+fb.x.toFixed(2), +fb.y.toFixed(2), +fb.z.toFixed(2)] : null, mage: [+rp0.x.toFixed(2), +rp0.z.toFixed(2)], fr: fr };
        }""")
        print('mage', r, flush=True)
        await snap('_v36_mage_fireball.png', 25)

        # ---- 5. 乡道：兔 · 三连跳中段 + 竖耳抖动 ----
        await goto_zone('country', 6)
        r = await pg.evaluate("""() => {
            var li = __dao.Life.zombies(6), rb = li.filter(function(o){ return o.k === 'rabbit'; })[0];
            var P = __dao.pstat; P.dead = false; __dao.Life.shieldBreak();
            rb.pv.st = 'calm'; rb.pv.t = 0; rb.pv.armed = true;
            var rp = rb.rig.root.position;
            __place(rp.x + 22, rp.z, 0, 0);
            var t = 1500, got = false, tries = 0;
            for (var i = 0; i < 1500 && !got; i++){
                t += 0.02; __dao.Life.update(0.02, t, 6); tries++;
                if (rb.rig.root.position.y > 0.095 && Math.abs(rb.rig.earL.rotation.x) > 0.10) got = true;
            }
            rp = rb.rig.root.position;
            var px = rp.x + 0.80, pz = rp.z + 2.65;
            var yawFace = Math.atan2(rp.x - px, rp.z - pz);
            __hideHero(); __close(px, pz, yawFace, 0.25, 0.55, 0.42, 0.40);
            return { got: got, tries: tries, y: +rb.rig.root.position.y.toFixed(3), earL: +rb.rig.earL.rotation.x.toFixed(2), earR: +rb.rig.earR.rotation.x.toFixed(2), st: rb.pv.st };
        }""")
        print('rabbit', r, flush=True)
        await snap('_v36_rabbit_hop.png', 25)

        # ---- 6. 天空：龙 · 摆尾加速（高机位侧拍）----
        await goto_zone('sky', 5)
        r = await pg.evaluate("""() => {
            var li = __dao.Life.zombies(5), dg = li.filter(function(o){ return o.k === 'dragon'; })[0];
            var P = __dao.pstat; P.dead = false; P.inv = 0; P.regenT = 0; P.hp = 100; __dao.Life.shieldBreak();
            __place(0, -6.0, Math.PI, 0.0);
            dg.pv.breathing = false; dg.pv.bt = 0; dg.pv.cd = 99;
            dg.pv.surgeT = 0; dg.pv.surgeCD = 0.01; dg.pv.surges = 0;
            var t = 1400, segX = 0;
            for (var i = 0; i < 24; i++){ t += 0.05; __dao.Life.update(0.05, t, 5); }
            segX = dg.rig.segs[6].position.x;
            var rp = dg.rig.root.position;
            __hideHero();
            var caList = [-2.4,-2.2,-2.0,-1.8,-1.6,-1.4,-1.2,-1.0,-0.8,-0.6];
            var fr = __frame(rp.x, rp.z, Math.PI, [rp.x, 6.55, rp.z], caList, 7.4, 6.55, 6.50, 600, 340,
                             [[rp.x, 7.45, rp.z], [rp.x, 5.65, rp.z]]);
            return { surges: dg.pv.surges, surgeT: +dg.pv.surgeT.toFixed(2), seg6x: +segX.toFixed(2), waveX: +dg.pv.waveX.toFixed(2), fr: fr };
        }""")
        print('dragon', r, flush=True)
        await snap('_v36_dragon_surge.png', 30)

        print('ERRS', errs, flush=True)
        await b.close()

    # ---- 合成审图网格（3×2）----
    items = [('_v36_elf_cast.png', '精灵 · 施法抬手（治愈时双臂前举 −1.30±0.14）'),
             ('_v36_immortal_dash.png', '仙人 · 御剑前倾加速（前倾 0.34 + 淡金光尾）'),
             ('_v36_deer_graze.png', '鹿 · 低头吃草（颈 −0.55→+2.20，头下探啃动）'),
             ('_v36_mage_fireball.png', '魔法师 · 火球投掷（举杖→挥落→橙金火球飞出）'),
             ('_v36_rabbit_hop.png', '兔 · 三连跳 + 竖耳抖动（0.42s 周期 0.12 高）'),
             ('_v36_dragon_surge.png', '龙 · 摆尾加速（波 2.0→5.6rad/s、尾摆幅 ×2.1）')]
    tw, th, lh = 620, 470, 34
    grid = Image.new('RGB', (tw * 3, (th + lh) * 2), (18, 22, 30))
    dr = ImageDraw.Draw(grid)
    try:
        font = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc', 20)
    except Exception:
        font = ImageFont.load_default()
    for i, (fn, label) in enumerate(items):
        im = Image.open(os.path.join(SH, fn)).convert('RGB').resize((tw, th))
        x = (i % 3) * tw; y = (i // 3) * (th + lh)
        grid.paste(im, (x, y))
        dr.text((x + 10, y + th + 4), label, fill=(240, 232, 200), font=font)
    out = os.path.join(SH, '_v36_review_grid.png')
    grid.save(out)
    print('grid', out, grid.size)


asyncio.run(main())
