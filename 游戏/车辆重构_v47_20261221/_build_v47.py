# -*- coding: utf-8 -*-
# v4.7 车辆重构：读 v46 → 用 _car_v47.js 的「手办质感 · 商业级」车辆替换 6 盒 + 4 圆柱的低模车；
#   ① car() 重写（轮廓挤出+倒角车身 / 玻璃 / 裙边·格栅·扩散器·轮拱 / 合金件 / 灯组 / 牌照 / 轮胎+5 辐轮辋），根级按材质 Bake.rigStatic 合并
#   ② 车轮滚动：g.userData.spin=[前轴,后轴]，carRoll(g, 位移) 驱动；城镇 upd / 城市 upd 按实际位移调用（红绿灯停车/回绕不滚）
#   ③ 标题 v4.7
import io, hashlib
D = '/home/user/道/游戏/车辆重构_v47_20261221/'
S = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
s = io.open(S + '万象世界_v46.html', encoding='utf-8').read()
CAR = io.open(D + '_car_v47.js', encoding='utf-8').read().rstrip('\n')

def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:140])
    s = s.replace(old, new)

def cut(a, b, new):
    global s
    assert s.count(a) == 1, ('a', s.count(a), a[:120])
    i = s.find(a); j = s.find(b, i + len(a))
    assert j > i, ('b', b[:120])
    s = s[:i] + new + s[j:]

# ---------- ③ 标题 ----------
rep('道 · 万象世界 v4.6（形象朝向 · ', '道 · 万象世界 v4.7（车辆重构 · 手办质感商业级城市车：倒角轮廓车身/玻璃/格栅/轮拱/轮辋五辐/自发光灯组+贯穿尾灯/滚动车轮，按材质合批 · 形象朝向 · ')

# ---------- ① car() 重写 ----------
cut('    function car(parent, color){', '    // v2.0 水面反射：', CAR + '\n')

# ---------- ② 城镇 upd：车轮按位移滚动 ----------
rep('''        cars.forEach(function(c3){
          c3.g.position.z += c3.dir * c3.sp * dt;
          if (c3.dir > 0 && c3.g.position.z > 10) c3.g.position.z = -55;
          if (c3.dir < 0 && c3.g.position.z < -55) c3.g.position.z = 10;
        });''',
'''        cars.forEach(function(c3){
          var dzc = c3.dir * c3.sp * dt; c3.g.position.z += dzc;
          if (c3.dir > 0 && c3.g.position.z > 10) c3.g.position.z = -55;
          else if (c3.dir < 0 && c3.g.position.z < -55) c3.g.position.z = 10;
          else carRoll(c3.g, 0, dzc);      // v4.7：车轮按沿车头位移滚动
        });''')

# ---------- ② 城市 upd：车轮按位移滚动（z 轴车受红绿灯/跟车影响，按真实位移滚；x 轴车同理） ----------
rep('''            c4.g.position.z = nz;
            if (c4.dir > 0 && c4.g.position.z > 12) c4.g.position.z = -62;
            if (c4.dir < 0 && c4.g.position.z < -62) c4.g.position.z = 12;
          } else {
            c4.g.position.x += c4.dir * c4.sp * dt;
            if (c4.dir > 0 && c4.g.position.x > 50) c4.g.position.x = -50;
            if (c4.dir < 0 && c4.g.position.x < -50) c4.g.position.x = 50;
          }''',
'''            var rolled = nz - c4.g.position.z;
            c4.g.position.z = nz;
            if (c4.dir > 0 && c4.g.position.z > 12) c4.g.position.z = -62;
            else if (c4.dir < 0 && c4.g.position.z < -62) c4.g.position.z = 12;
            else carRoll(c4.g, 0, rolled);   // v4.7：按沿车头位移滚动（等红灯/跟车停住 → 轮不转）
          } else {
            var dxc = c4.dir * c4.sp * dt; c4.g.position.x += dxc;
            if (c4.dir > 0 && c4.g.position.x > 50) c4.g.position.x = -50;
            else if (c4.dir < 0 && c4.g.position.x < -50) c4.g.position.x = 50;
            else carRoll(c4.g, dxc, 0);
          }''')

out = D + '万象世界_v47.html'
io.open(out, 'w', encoding='utf-8').write(s)
io.open(S + '万象世界_v47.html', 'w', encoding='utf-8').write(s)
io.open(S + '万象世界.html', 'w', encoding='utf-8').write(s)
print('v47', len(s.encode('utf-8')), hashlib.md5(s.encode('utf-8')).hexdigest())