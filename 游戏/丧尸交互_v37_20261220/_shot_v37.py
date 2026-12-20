# -*- coding: utf-8 -*-
# v3.7 截图：城镇丧尸扑抓前摇 / 扑抓骤停 / 定身符镇住；大厦星火倒地 / 定身符镇住；山野仙缘金辉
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
window.__close = function(px, pz, yaw, ca, cd, cy, ly){
  var P = __dao.player, L = __dao.look;
  P.x = px; P.z = pz; P.speed = 0; P.jy = 0; P.vy = 0; P.ride = false;
  L.yaw = yaw; L.pitch = 0.05;
  window.__closeup = -cd; window.__closeupYaw = ca; window.__closeupY = cy; window.__closeupLY = ly;
};
window.__hideHero = function(){ var m = __dao.sprite.material; m.transparent = true; m.opacity = 0; m.visible = false; m.needsUpdate = true; __dao.hero.scale.set(0.001, 0.001, 0.001); };
window.__showHero = function(){ var m = __dao.sprite.material; m.transparent = true; m.opacity = 1; m.visible = true; m.needsUpdate = true; __dao.hero.scale.set(1, 1, 1); window.__closeup = 0; };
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
    var err = Math.hypot(sx - wantX, sy - wantY), ok = (v.z < 1 && sx > 140 && sx < 900 && sy > 150 && sy < 610);
    if (ok && extra) for (var k = 0; k < extra.length; k++){
      var e = extra[k], vv = new THREE.Vector3(e[0], e[1], e[2]).project(cam);
      var ex = (vv.x * 0.5 + 0.5) * 1000, ey = (1 - (vv.y * 0.5 + 0.5)) * 760;
      if (vv.z > 1 || ex < 110 || ex > 925 || ey < 120 || ey > 630) { ok = false; break; }
    }
    if (ok && err < bestErr){ bestErr = err; best = { ca: ca, sx: +sx.toFixed(0), sy: +sy.toFixed(0) }; }
  }
  if (!best) best = { ca: caList[Math.floor(caList.length / 2)], sx: -1, sy: -1 };
  __close(px, pz, yawFace, best.ca, cd, cy, ly);
  return best;
};
// 取证时冻结 Life 更新（保留主循环相机/人物），让 0.5s 前摇等短窗口姿态稳定
window.__freeze = function(){ if (!window.__uf){ window.__uf = __dao.Life.update; __dao.Life.update = function(dt, t, idx){ return window.__uf(0, t, idx); }; } };
window.__unfreeze = function(){ if (window.__uf){ __dao.Life.update = window.__uf; window.__uf = null; } };
window.__step = function(dt, n, t, idx){ for (var i = 0; i < n; i++){ t += dt; __dao.Life.update(dt, t, idx); } return t; };
window.__resetP = function(hp){
  var P = __dao.pstat; P.dead = false; P.inv = 0; P.regenT = 0; P.shieldT = 0; P.blessT = 0; P.hp = (hp == null ? 100 : hp);
  try { __dao.Life.shieldBreak(); } catch(e){}
};
0;
'''

CAL = '[-0.6,-0.5,-0.4,-0.3,-0.2,-0.1,0,0.1,0.2,0.3,0.4,0.5,0.6]'

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium',
            args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1000, 'height': 760})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.goto('file://' + os.path.join(D, '万象世界_v37.html'), timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.Life && window.__dao.Life.cfg', timeout=90000)
        await pg.wait_for_timeout(1200)
        await pg.evaluate(HELP)

        async def goto_zone(name, idx):
            await pg.evaluate('() => { __unfreeze(); window.__closeup = 0; }')
            await pg.evaluate('(k) => { __dao.setZone(k); }', name)
            await pg.wait_for_function('(i) => !!(__dao.World.info(i) && __dao.World.info(i).root)', arg=idx, timeout=120000)
            await pg.wait_for_timeout(1500)

        async def snap(fn, wait=30):
            await pg.wait_for_timeout(wait)
            await pg.screenshot(path=os.path.join(SH, fn))
            print('shot', fn, flush=True)

        # ---- 1. 城镇街道：丧尸扑抓前摇（后仰举臂 0.5s 窗口内）----
        await goto_zone('town', 7)
        r = await pg.evaluate("""() => {
            __resetP(100);
            var li = __dao.Life.zombies(7), z = li.filter(function(o){ return o.k === 'zombie'; })[0];
            z.x = 0; z.z = -30;
            z.st = 'walk'; z.zt = 0; z.zaCD = 0; z.zaHit = false; z.pres = 0; z.attacks = 0;
            z.rig.root.rotation.x = 0; z.rig.root.position.set(z.x, 0, z.z);
            __dao.player.x = z.x; __dao.player.z = z.z + 1.8; __dao.look.yaw = Math.PI;
            var t = 2000; t = __step(0.05, 8, t, 7);          // 0.40s：前摇中段
            var rp = z.rig.root.position;
            __freeze(); __hideHero();
            var px = rp.x + 1.15, pz = rp.z + 2.60;
            var yawFace = Math.atan2(rp.x - px, rp.z - pz);
            var ex = [[rp.x, rp.y + 1.88, rp.z], [rp.x, 0.04, rp.z]];
            var fr = __frame(px, pz, yawFace, [rp.x, rp.y + 0.95, rp.z], %s, 2.60, 1.78, 0.95, 560, 372, ex);
            return { st: z.st, zt: +z.zt.toFixed(2), rx: +z.rig.root.rotation.x.toFixed(2), armL: +z.rig.armL.rotation.x.toFixed(2), armR: +z.rig.armR.rotation.x.toFixed(2), fr: fr };
        }""" % CAL)
        print('town_pre', r, flush=True)
        await snap('_v37_town_pre.png', 30)

        # ---- 2. 城镇街道：丧尸扑抓骤停（前倾刹停）----
        r = await pg.evaluate("""() => {
            __unfreeze();
            __resetP(100);
            var li = __dao.Life.zombies(7), z = li.filter(function(o){ return o.k === 'zombie'; })[0];
            z.x = 0; z.z = -30;
            z.st = 'walk'; z.zt = 0; z.zaCD = 0; z.zaHit = false; z.grabs = 0; z.attacks = 0;
            z.rig.root.rotation.x = 0; z.rig.root.position.set(z.x, 0, z.z);
            __dao.player.x = z.x; __dao.player.z = z.z + 1.8; __dao.look.yaw = Math.PI;
            var t = 2100; t = __step(0.05, 1, t, 7);
            var g = 0; while (z.st !== 'stun' && g++ < 40){ t = __step(0.05, 1, t, 7); }
            t = __step(0.05, 2, t, 7);                         // 骤停 0.10s：前倾到最前
            var rp = z.rig.root.position, pp = __dao.player;
            var hx = rp.x - pp.x, hz = rp.z - pp.z, hd = Math.hypot(hx, hz) || 0.01;
            var a = Math.atan2(-hx / hd, -hz / hd) - 0.85;    // 机位放在丧尸侧前方（背街一侧），避开垃圾箱
            var px = rp.x + Math.sin(a) * 2.4, pz = rp.z + Math.cos(a) * 2.4;
            var yawFace = Math.atan2(rp.x - px, rp.z - pz);
            __freeze(); __hideHero();
            var ex = [[rp.x, rp.y + 1.72, rp.z], [rp.x, 0.04, rp.z]];
            var fr = __frame(px, pz, yawFace, [rp.x, rp.y + 0.88, rp.z], %s, 2.40, 1.80, 0.90, 560, 380, ex);
            return { st: z.st, zt: +z.zt.toFixed(2), rx: +z.rig.root.rotation.x.toFixed(2), armL: +z.rig.armL.rotation.x.toFixed(2), hp: __dao.pstat.hp, grabs: z.grabs, fr: fr };
        }""" % CAL)
        print('town_stun', r, flush=True)
        await snap('_v37_town_stun.png', 30)

        # ---- 3. 城镇街道：定身符镇住丧尸（金环 + 倒地不起）----
        r = await pg.evaluate("""() => {
            __unfreeze();
            __resetP(100);
            var li = __dao.Life.zombies(7), z = li.filter(function(o){ return o.k === 'zombie'; })[0];
            z.x = 0; z.z = -30;
            z.st = 'walk'; z.zt = 0; z.zaCD = 99; z.rig.root.rotation.x = 0; z.rig.root.position.set(z.x, 0, z.z);
            __dao.player.x = z.x; __dao.player.z = z.z + 4.2; __dao.look.yaw = Math.PI;
            __dao.Skills.st.seal = 0;
            var cast = __dao.Skills.cast('seal');
            var t = 2200; t = __step(0.05, 3, t, 7);
            var rp = z.rig.root.position;
            var px = rp.x + 0.9, pz = rp.z + 2.45;
            var yawFace = Math.atan2(rp.x - px, rp.z - pz);
            __freeze(); __hideHero();
            var ex = [[rp.x, 0.10, rp.z + 1.05], [rp.x, 0.10, rp.z - 1.05], [rp.x, 0.08, rp.z]];
            var fr = __frame(px, pz, yawFace, [rp.x, 0.55, rp.z], %s, 2.55, 1.50, 0.46, 550, 392, ex);
            return { cast: cast, st: z.st, rx: +z.rig.root.rotation.x.toFixed(2), ring: !!z.ring, bubble: document.getElementById('bubble').textContent, fr: fr };
        }""" % CAL)
        print('town_seal', r, flush=True)
        await snap('_v37_town_seal.png', 30)

        # ---- 4. 高楼大厦：星火命中丧尸 → 倒地 ----
        await goto_zone('city', 9)
        r = await pg.evaluate("""() => {
            __resetP(100);
            if (__dao.Life.shieldBreak) __dao.Life.shieldBreak();
            var li = __dao.Life.zombies(9), zs = li.filter(function(o){ return o.k === 'zombie'; });
            var z0 = zs[0], z1 = zs[1];
            [z0, z1].forEach(function(z){ z.st = 'walk'; z.zt = 0; z.zaCD = 99; z.rig.root.rotation.x = 0; z.rig.root.position.set(z.x, 0, z.z); });
            __dao.player.x = z1.x; __dao.player.z = z1.z + 3.0; __dao.look.yaw = Math.PI;
            __dao.Skills.st.star = 0;
            var cast = __dao.Skills.cast('star');
            var t = 2300, sb = '';
            for (var i = 0; i < 30 && z1.st === 'walk'; i++){ t += 0.05; __dao.Skills.tick(0.05, t); __dao.Life.update(0.05, t, 9); }
            sb = document.getElementById('bubble').textContent;
            t = __step(0.05, 3, t, 9);                         // 倒地 0.15s，躺倒中
            if (__dao.Life.shieldBreak) __dao.Life.shieldBreak();
            __dao.pstat.shieldT = 0;
            document.getElementById('bubble').textContent = sb;
            var rp = z1.rig.root.position;
            var px = rp.x + 0.9, pz = rp.z + 2.5;
            var yawFace = Math.atan2(rp.x - px, rp.z - pz);
            __freeze(); __hideHero();
            var ex = [[rp.x, 0.10, rp.z + 1.05], [rp.x, 0.10, rp.z - 1.05], [__dao.player.x, 1.05, __dao.player.z]];
            var fr = __frame(px, pz, yawFace, [rp.x, 0.55, rp.z], %s, 2.62, 1.52, 0.48, 560, 392, ex);
            return { cast: cast, st: z1.st, rx: +z1.rig.root.rotation.x.toFixed(2), bubble: sb, fr: fr };
        }""" % CAL)
        print('city_star', r, flush=True)
        await snap('_v37_city_star.png', 30)

        # ---- 5. 高楼大厦：第二只丧尸被定身符镇住 ----
        r = await pg.evaluate("""() => {
            __unfreeze();
            __resetP(100);
            var li = __dao.Life.zombies(9), zs = li.filter(function(o){ return o.k === 'zombie'; });
            var z1 = zs[1];
            z1.st = 'walk'; z1.zt = 0; z1.zaCD = 99; z1.rig.root.rotation.x = 0; z1.rig.root.position.set(z1.x, 0, z1.z);
            __dao.player.x = z1.x; __dao.player.z = z1.z + 4.2; __dao.look.yaw = Math.PI;
            __dao.Skills.st.seal = 0;
            var cast = __dao.Skills.cast('seal');
            if (__dao.Life.shieldBreak) __dao.Life.shieldBreak(); __dao.pstat.shieldT = 0;
            var t = 2400; t = __step(0.05, 3, t, 9);
            var rp = z1.rig.root.position;
            var px = rp.x + 1.0, pz = rp.z + 2.5;
            var yawFace = Math.atan2(rp.x - px, rp.z - pz);
            __freeze(); __hideHero();
            var ex = [[rp.x, 0.10, rp.z + 1.05], [rp.x, 0.10, rp.z - 1.05], [rp.x, 0.08, rp.z]];
            var fr = __frame(px, pz, yawFace, [rp.x, 0.55, rp.z], %s, 2.60, 1.52, 0.48, 550, 392, ex);
            return { cast: cast, st: z1.st, rx: +z1.rig.root.rotation.x.toFixed(2), ring: !!z1.ring, fr: fr };
        }""" % CAL)
        print('city_seal', r, flush=True)
        await snap('_v37_city_seal.png', 30)

        # ---- 6. 山野：仙人赐福三枚凝「仙缘」金辉护体 ----
        await goto_zone('mountain', 1)
        r = await pg.evaluate("""() => {
            __unfreeze(); __showHero();
            var P = __dao.pstat; __resetP(50); P.bless = 2; P.blessUsed = 0;
            var li = __dao.Life.zombies(1), im = li.filter(function(o){ return o.k === 'immortal'; })[0];
            var t = 2500; t = __step(0.05, 2, t, 1);
            im.pv.armed = true; im.pv.rearmR = 2.6;
            var bp = im.rig.root.position;
            var px = bp.x + 0.48, pz = bp.z + 1.12;
            var yaw = Math.atan2(bp.x - px, bp.z - pz);
            __dao.player.x = px; __dao.player.z = pz; __dao.look.yaw = yaw; __dao.look.pitch = 0.16;
            __dao.player.speed = 0; __dao.player.jy = 0;
            t = __step(0.05, 4, t, 1);                        // 触发第 3 枚 → 仙缘
            __dao.look.yaw = yaw; __dao.look.pitch = 0.16;
            __freeze();
            return { hp: P.hp, bless: P.bless, used: P.blessUsed, blessT: +P.blessT.toFixed(2), vis: __dao.Life.bless().visible,
                     bubble: document.getElementById('bubble').textContent, chip: document.getElementById('blessChip').textContent,
                     hpChip: document.getElementById('hpChip').textContent, rings: __dao.Life.fx().filter(function(q){ return q.kind === 'bring'; }).length };
        }""")
        print('immortal', r, flush=True)
        await snap('_v37_immortal_bless.png', 60)

        print('ERRS', errs, flush=True)
        await b.close()

    # ---- 合成审图网格（3×2）----
    items = [('_v37_town_pre.png', '城镇街道 · 丧尸扑抓前摇（0.5s 后仰举臂蓄势，可闪避）'),
             ('_v37_town_stun.png', '城镇街道 · 丧尸扑抓骤停（扑抓后前倾刹停 0.6s）'),
             ('_v37_town_seal.png', '城镇街道 · 定身符镇住丧尸（金环倒地，不再起）'),
             ('_v37_city_star.png', '高楼大厦 · 星火命中丧尸倒地（三息便起，可再镇）'),
             ('_v37_city_seal.png', '高楼大厦 · 定身符镇住第二只丧尸'),
             ('_v37_immortal_bless.png', '山野 · 三枚赐福凝「仙缘」（气血 +20，金辉护体 2.5s）')]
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
    out = os.path.join(SH, '_v37_review_grid.png')
    grid.save(out)
    print('grid', out, grid.size)


asyncio.run(main())