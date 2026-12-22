# -*- coding: utf-8 -*-
# v5.0 灵兽棚拍：接管 renderer.render，把每种动物单独放进中性影棚，拍 front34 / side 两张
# 用法: _studio_v50.py <html> <tag>
import asyncio, os, sys, json
from playwright.async_api import async_playwright
D = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
W = '/home/user/道/游戏/灵兽重构_v50_20261222/view/'
FN = sys.argv[1]; TAG = sys.argv[2]
KINDS = ['deer', 'rabbit', 'ox', 'sheep', 'chicken', 'dog', 'dragon']
JS = r"""
window.__studioInit = function(){
  var T = THREE, r = __dao.renderer;
  var sc = new T.Scene(); sc.background = new T.Color(0x2b3138);
  sc.add(new T.HemisphereLight(0xdfeaff, 0x3a3a34, 0.95));
  var key = new T.DirectionalLight(0xfff1dc, 1.55); key.position.set(5, 9, 7); sc.add(key);
  var rim = new T.DirectionalLight(0xbcd8ff, 0.95); rim.position.set(-6, 5, -7); sc.add(rim);
  var fill = new T.DirectionalLight(0xffffff, 0.35); fill.position.set(-4, 2, 6); sc.add(fill);
  var cam = new T.PerspectiveCamera(32, 1280 / 800, 0.05, 200);
  var grp = new T.Group(); sc.add(grp);
  var floor = new T.Mesh(new T.CircleGeometry(30, 48), new T.MeshStandardMaterial({ color: 0x3c434c, roughness: 0.95 }));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -0.001; sc.add(floor);
  var orig = r.render.bind(r);
  window.__studio = { sc: sc, cam: cam, grp: grp, r: r, floor: floor, orig: orig };
  r.render = function(){};   // 停掉游戏主循环渲染，改由 __studioPose 单帧手动渲染（避免循环里其它子系统空转）
  var cv = r.domElement;
  Array.prototype.forEach.call(document.body.children, function(el){ if (el !== cv && !el.contains(cv)) el.style.display = 'none'; });
  cv.style.position = 'fixed'; cv.style.left = '0'; cv.style.top = '0'; cv.style.width = '1280px'; cv.style.height = '800px';
};
window.__studioPose = function(kind, view){
  var S = window.__studio, T = THREE, g = S.grp;
  while (g.children.length) g.remove(g.children[0]);
  var rig = __dao.Life._build[kind]();
  g.add(rig.root);
  rig.root.position.set(0, 0, 0); rig.root.rotation.set(0, 0, 0);
  rig.root.updateMatrixWorld(true);
  var box = new T.Box3().setFromObject(rig.root), c = box.getCenter(new T.Vector3()), sz = box.getSize(new T.Vector3());
  var R = Math.max(sz.x, sz.y, sz.z);
  if (kind !== 'dragon'){
    rig.root.position.y = -box.min.y + 0.002;
    c.y -= box.min.y - 0.002;
  } else {
    c.z -= 0.6;
  }
  rig.root.updateMatrixWorld(true);
  var dir = view === 'side' ? new T.Vector3(1, 0.10, 0.02) : (view === 'front' ? new T.Vector3(0, 0.10, 1) : new T.Vector3(0.55, 0.30, 0.80));
  dir.normalize();
  var dist = R * (kind === 'dragon' ? 1.55 : 2.35) + 0.25;
  S.cam.position.copy(c).add(dir.multiplyScalar(dist));
  S.cam.lookAt(c);
  S.cam.updateMatrixWorld(true);
  return { R: +R.toFixed(2), c: c.toArray().map(function(v){ return +v.toFixed(2); }) };
};
0;
"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1280, 'height': 800})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.goto('file://' + D + FN, timeout=180000)
        await pg.wait_for_function('window.__dao && window.__dao.monsters.length >= 5', timeout=120000)
        await pg.wait_for_timeout(1200)
        await pg.evaluate(JS)
        info = await pg.evaluate("() => { try { __studioInit(); return ['ok', typeof window.__studio, document.body.children.length]; } catch(e){ return ['err', String(e)]; } }")
        print('INIT', info)
        await pg.wait_for_timeout(600)
        print('WARM', await pg.evaluate("() => { for (var i=0;i<5;i++){ try { var S=window.__studio; S.orig(S.sc, S.cam); return 'ok '+i; } catch(e){} } return 'fail'; }"))
        await pg.wait_for_timeout(300)
        print('AFTER', await pg.evaluate("() => [typeof window.__studio, typeof window.__studioPose]"))
        for k in KINDS:
            for v in ('front34', 'side'):
                r = await pg.evaluate("(a) => __studioPose(a[0], a[1])", [k, v])
                await pg.wait_for_timeout(250)
                rr = ''
                for attempt in range(4):
                    rr = await pg.evaluate("() => { try { var S=window.__studio; S.orig(S.sc, S.cam); return 'ok'; } catch(e){ return 'ERR '+String(e); } }")
                    if rr == 'ok': break
                    await pg.wait_for_timeout(250)
                await pg.wait_for_timeout(200)
                await pg.screenshot(path=os.path.join(W, '%s_%s_%s.png' % (TAG, k, v)))
                print(TAG, k, v, r, rr)
        print('errs', len(errs), errs[:3])
        await b.close()
asyncio.run(main())
