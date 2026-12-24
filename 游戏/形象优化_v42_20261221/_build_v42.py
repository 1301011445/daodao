# -*- coding: utf-8 -*-
# v4.2 形象优化：读 v41 → ①2D 立绘/坐骑材质 toneMapped:false（原画色彩直出，不再被 ACES 洗白）②脚下硬黑圆盘换成径向渐变软边落影并跟随主角（跳/骑/呼吸收放）→ 写 v42 + 万象世界.html
import io, hashlib
S = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
s = io.open(S + '万象世界_v41.html', encoding='utf-8').read()

def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90])
    s = s.replace(old, new)

# 1) 立绘 / 坐骑：不走 ACES 色调映射
rep("""  var mountSprite = new THREE.Sprite(new THREE.SpriteMaterial({
    map:texMount, transparent:true, depthWrite:false, depthTest:true, color:0xffffff, fog:false }));""",
"""  var mountSprite = new THREE.Sprite(new THREE.SpriteMaterial({
    map:texMount, transparent:true, depthWrite:false, depthTest:true, color:0xffffff, fog:false, toneMapped:false }));   // v4.2：立绘原画色彩直出""")
rep("""  var sprite = new THREE.Sprite(new THREE.SpriteMaterial({
    map:texGirl, transparent:true, depthWrite:false, depthTest:true, color:0xffffff, fog:false }));""",
"""  var sprite = new THREE.Sprite(new THREE.SpriteMaterial({
    map:texGirl, transparent:true, depthWrite:false, depthTest:true, color:0xffffff, fog:false, toneMapped:false }));   // v4.2：原画色彩直出（不吃 ACES，原来发灰发白）""")

# 2) 软边落影
rep("""  var shadow = new THREE.Mesh(new THREE.CircleGeometry(1.0, 28),
    new THREE.MeshBasicMaterial({ color:0x000000, transparent:true, opacity:0.38,
      depthWrite:false }));
  shadow.rotation.x = -Math.PI/2;
  shadow.position.set(0, 0.13, 0);
  scene.add(shadow);""",
"""  // v4.2 形象优化：径向渐变软边落影（原为硬边黑圆盘，且从未跟随主角 → 立绘像贴画）
  var _shTx = (function(){ var c = document.createElement('canvas'); c.width = c.height = 128; var g = c.getContext('2d');
    var gr = g.createRadialGradient(64, 64, 4, 64, 64, 62); gr.addColorStop(0, 'rgba(0,0,0,0.70)'); gr.addColorStop(0.5, 'rgba(0,0,0,0.40)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
  var shadow = new THREE.Mesh(new THREE.PlaneGeometry(2.0, 1.2),
    new THREE.MeshBasicMaterial({ map:_shTx, transparent:true, opacity:0.6, depthWrite:false, toneMapped:false }));
  shadow.rotation.x = -Math.PI/2;
  shadow.position.set(0, 0.135, 0);
  scene.add(shadow);""")

# 3) 落影跟随
rep("    shadow.material.opacity = 0.34 - anim.pulse * 0.10;\n",
"""    // v4.2：落影跟随主角（站/走/骑/起跳收放），不再钉死在原点
    var shJump = Math.max(0.32, 1 - player.jy * 0.55);
    var shW = player.ride ? 1.22 : 0.74;
    shadow.position.x = player.x; shadow.position.z = player.z + (player.ride ? 0.06 : 0.0);
    shadow.position.y = 0.135 + player.jy * 0.0;
    shadow.scale.set(shW * shJump, (player.ride ? 0.95 : 1.0) * shJump, 1);
    shadow.material.opacity = (0.66 - anim.pulse * 0.14) * (use2D ? 1.0 : 0.85);
""")

# 4) 标题
rep('<title>道 · 万象世界 v4.1（界面优化 · 墨金玻璃 3.0 ·', '<title>道 · 万象世界 v4.2（形象优化 · 立绘原画直出+软边落影跟随 · 界面优化 · 墨金玻璃 3.0 ·')

io.open(S + '万象世界_v42.html', 'w', encoding='utf-8').write(s)
io.open(S + '万象世界.html', 'w', encoding='utf-8').write(s)
b = s.encode('utf-8'); print('v42', len(b), hashlib.md5(b).hexdigest())
for k in ['toneMapped:false', '_shTx', 'shJump']: print(' ', k, s.count(k))
