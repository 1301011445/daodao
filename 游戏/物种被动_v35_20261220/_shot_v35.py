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


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium',
            args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1000, 'height': 760})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.goto('file://' + os.path.join(D, '万象世界_v35.html'), timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.Life && window.__dao.Life.cfg', timeout=90000)
        await pg.wait_for_timeout(1200)
        await pg.evaluate(HELP)

        async def goto_zone(name, idx):
            await pg.evaluate('(k) => __dao.setZone(k)', name)
            await pg.wait_for_function('(i) => !!(__dao.World.info(i) && __dao.World.info(i).root)', arg=idx, timeout=120000)
            await pg.wait_for_timeout(1500)

        async def snap(fn, wait=600):
            await pg.wait_for_timeout(wait)
            await pg.screenshot(path=os.path.join(SH, fn))
            print('shot', fn, flush=True)

        # ---- 1. 山野：精灵 · 治愈光环 ----
        await goto_zone('mountain', 1)
        r = await pg.evaluate('''() => {
            var li = __dao.Life.zombies(1), e = li.filter(function(o){ return o.k === 'elf'; })[0];
            var P = __dao.pstat; P.dead = false; P.inv = 0; P.regenT = 0; P.shieldT = 0; P.hp = 70; __dao.Life.shieldBreak();
            var rp = e.rig.root.position, px = rp.x, pz = rp.z + 2.2;
            __place(px, pz, Math.PI, 0.10);
            var t = 1000; for (var i = 0; i < 40; i++){ t += 0.05; __dao.Life.update(0.05, t, 1); }
            rp = e.rig.root.position;
            var yaw = __autoView(1, px, pz, 0.10, [Math.PI], [[rp.x, 0.45, rp.z], [rp.x, 1.0, rp.z]]);
            return { hp: P.hp, on: e.pv.on, ringOp: e.pv.ring.material.opacity, chip: document.getElementById('hpChip').textContent, yaw: yaw };
        }''')
        print('elf', r, flush=True)
        await snap('_v35_elf_aura.png', 500)

        # ---- 2. 山野：仙人 · 赐福 ----
        r = await pg.evaluate('''() => {
            var li = __dao.Life.zombies(1), im = li.filter(function(o){ return o.k === 'immortal'; })[0];
            var P = __dao.pstat; P.dead = false; P.inv = 0; P.regenT = 0; P.bless = 0;
            im.pv.armed = true; im.pv.n = 0;
            var rp = im.rig.root.position, px = rp.x + 0.35, pz = rp.z + 1.7;
            __place(px, pz, Math.PI, 0.06);
            var t = 1100, got = false, steps = 0;
            for (var i = 0; i < 240 && !got; i++){ t += 0.05; __dao.Life.update(0.05, t, 1); steps++; if (P.bless > 0) got = true; }
            im.pv.rearmR = 999;      // 取证期间不再次触发，保持「第 1 枚」
            for (var j = 0; j < 13; j++){ t += 0.05; __dao.Life.update(0.05, t, 1); }
            rp = im.rig.root.position;
            var m = __dao.Life.fx().filter(function(q){ return q.kind === 'mote'; });
            var yaw = __autoView(1, px, pz, 0.06, [Math.PI], [[rp.x, rp.y + 0.4, rp.z], [rp.x, rp.y + 1.0, rp.z]]);
            return { got: got, steps: steps, bless: P.bless, moteN: m.length, moteY: m.length ? m[0].y : -1, bubble: document.getElementById('bubble').textContent, yaw: yaw };
        }''')
        print('immortal', r, flush=True)
        await snap('_v35_immortal_bless.png', 450)

        # ---- 3. 山野：鹿 · 受惊逃跑 ----
        r = await pg.evaluate('''() => {
            var li = __dao.Life.zombies(1), d = li.filter(function(o){ return o.k === 'deer'; })[0];
            var P = __dao.pstat; P.dead = false; __dao.Life.shieldBreak();
            d.pv.st = 'calm'; d.pv.armed = true; d.pv.t = 0;
            var rp = d.rig.root.position, px = rp.x + 2.1, pz = rp.z + 0.95;
            __place(px, pz, Math.PI, 0.09);
            var t = 1200, trig = false;
            for (var i = 0; i < 10 && !trig; i++){ t += 0.05; __dao.Life.update(0.05, t, 1); if (d.pv.st === 'flee') trig = true; }
            for (var j = 0; j < 4; j++){ t += 0.05; __dao.Life.update(0.05, t, 1); }
            rp = d.rig.root.position;
            var yaw = __autoView(1, px, pz, 0.09, [Math.PI], [[rp.x, 0.5, rp.z], [rp.x, 1.0, rp.z]]);
            return { trig: trig, st: d.pv.st, x: rp.x, z: rp.z, yaw: yaw };
        }''')
        print('deer', r, flush=True)
        await snap('_v35_deer_flee.png', 500)

        # ---- 4. 河流：魔法师 · 护盾 ----
        await goto_zone('river', 3)
        r = await pg.evaluate('''() => {
            var li = __dao.Life.zombies(3), m = li.filter(function(o){ return o.k === 'mage'; })[0];
            var P = __dao.pstat; P.dead = false; P.inv = 0; P.regenT = 0; P.shieldT = 0; P.hp = 100; __dao.Life.shieldBreak();
            var rp = m.rig.root.position, px = rp.x, pz = rp.z + 2.0;
            __place(px, pz, Math.PI, 0.10);
            m.pv.cd = 0; m.pv.casts = 0; m.pv.flash = 0;
            var t = 1300; for (var i = 0; i < 4; i++){ t += 0.05; __dao.Life.update(0.05, t, 3); }
            rp = m.rig.root.position;
            var yaw = __autoView(3, px, pz, 0.10, [Math.PI], [[rp.x, 1.3, rp.z], [rp.x, 0.6, rp.z]]);
            return { casts: m.pv.casts, shieldT: P.shieldT, flash: m.pv.flash, sh: __dao.Life.shield(), bubble: document.getElementById('bubble').textContent, yaw: yaw };
        }''')
        print('mage', r, flush=True)
        await snap('_v35_mage_shield.png', 450)

        # ---- 5. 天空：龙 · 吐息 ----
        await goto_zone('sky', 5)
        r = await pg.evaluate('''() => {
            var li = __dao.Life.zombies(5), dg = li.filter(function(o){ return o.k === 'dragon'; })[0];
            var P = __dao.pstat; P.dead = false; P.inv = 0; P.regenT = 0; P.hp = 100; __dao.Life.shieldBreak();
            __place(0, -6.0, Math.PI, -0.34);
            dg.pv.breathing = false; dg.pv.breaths = 0; dg.pv.bt = 0; dg.pv.em = 0; dg.pv.cd = 0.05;
            var t = 1400; for (var i = 0; i < 15; i++){ t += 0.05; __dao.Life.update(0.05, t, 5); }
            var rp = dg.rig.root.position;
            var yaw = __autoView(5, 0, -6.0, -0.34, [Math.PI], [[rp.x, 6.4, rp.z]]);
            var m = __dao.Life.fx().filter(function(q){ return q.kind === 'flame'; });
            return { breathing: dg.pv.breathing, flames: m.length, dgx: rp.x, dgz: rp.z, hp: P.hp, yaw: yaw };
        }''')
        print('dragon', r, flush=True)
        await snap('_v35_dragon_breath.png', 350)

        # ---- 6. 溪流：兔 · 受惊逃跑 ----
        await goto_zone('stream', 2)
        r = await pg.evaluate('''() => {
            var li = __dao.Life.zombies(2), rb = li.filter(function(o){ return o.k === 'rabbit'; })[0];
            var P = __dao.pstat; P.dead = false; __dao.Life.shieldBreak();
            rb.pv.st = 'calm'; rb.pv.armed = true; rb.pv.t = 0;
            var rp = rb.rig.root.position, px = rp.x + 2.1, pz = rp.z + 0.95;
            __place(px, pz, Math.PI, 0.09);
            var t = 1500, trig = false;
            for (var i = 0; i < 10 && !trig; i++){ t += 0.05; __dao.Life.update(0.05, t, 2); if (rb.pv.st === 'flee') trig = true; }
            for (var j = 0; j < 4; j++){ t += 0.05; __dao.Life.update(0.05, t, 2); }
            rp = rb.rig.root.position;
            var yaw = __autoView(2, px, pz, 0.09, [Math.PI], [[rp.x, 0.2, rp.z], [rp.x, 0.4, rp.z]]);
            return { trig: trig, st: rb.pv.st, x: rp.x, z: rp.z, yaw: yaw };
        }''')
        print('rabbit', r, flush=True)
        await snap('_v35_rabbit_flee.png', 500)

        print('ERRS', errs, flush=True)
        await b.close()

    # ---- 合成审图网格（3×2）----
    items = [('_v35_elf_aura.png', '精灵 · 治愈光环（3m 内 +1HP/s，脚下淡青圈）'),
             ('_v35_mage_shield.png', '魔法师 · 护盾（5m 内 2s 淡紫罩，20s 一次）'),
             ('_v35_immortal_bless.png', '仙人 · 赐福（2m 内落小光点，+1 计数）'),
             ('_v35_dragon_breath.png', '龙 · 吐息（6s 一次表演火焰，不伤人）'),
             ('_v35_deer_flee.png', '鹿 · 受惊逃跑（2.5m 内跑开 3m，3s 回位）'),
             ('_v35_rabbit_flee.png', '兔 · 受惊逃跑（2.5m 内跑开 3m，3s 回位）')]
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
    out = os.path.join(SH, '_v35_review_grid.png')
    grid.save(out)
    print('grid', out, grid.size)


asyncio.run(main())