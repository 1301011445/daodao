# -*- coding: utf-8 -*-
# 生成 _ped_v49.js：在 v48 行人基础上做 v4.9 角色动作优化
#   ① 关节化骨架：新增躯干组 body、膝关节 knees[2]、肘关节 elbows[2]（都挂进 userData.walk，Bake.rigWalk 自动保护）
#   ② walkSwing 重写：髋摆 + 摆动腿屈膝抬脚（过摆期峰值，落步前伸直）+ 肘屈 + 躯干起伏/前倾/反向扭肩 + 头稳
#   ③ 新增 pedIdle：站定不再四肢硬归零，呼吸 + 重心轻移 + 转头张望 + 肘微屈
#   ④ 角色小修：男式衬衫下摆外扩 0.186→0.176（v4.8 遗留「侧视衣摆略宽」）
import io, re
D = '/home/user/道/游戏/角色动作_v49_20261222/'
p = D + '_ped_v49.js'
s = io.open(p, encoding='utf-8').read()

def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:120])
    s = s.replace(old, new)

# ① 头注释
rep('// ===== v4.8 行人重构：手办质感 · 商业级行人（成人比例 · 五官清楚 · 程序化贴图 2× 超采样 · PBR + envMap · 按材质合批）=====',
    '// ===== v4.9 角色动作优化：关节化行人（髋-膝-踝两段腿 / 肩-肘两段臂 / 躯干组）· 手办质感 · 程序化贴图 2× 超采样 · PBR + envMap =====')
rep('    // 接口与 v2.9 完全一致：person(parent, top, bottom, opt) → Group；g.userData.walk = {legs:[L,R], arms:[L,R], head}',
    '    // 接口：person(parent, top, bottom, opt) → Group；g.userData.walk = {legs:[L,R], arms:[L,R], head, knees:[L,R], elbows:[L,R], body}\n    // v4.9 动作层：walkSwing(g, phase, amp, {run}) 关节化步态；pedIdle(g, t, seed) 站定待机；旧字段 legs/arms/head 语义不变')

# ② 躯干组 body
rep('      var g = new G.Group();\n      var seed = opt.seed || 0;',
    '      var g = new G.Group();\n      var body = grp(g, 0, 0, 0);          // v4.9：躯干组（起伏/前倾/反向扭肩都转它，腿仍挂在根上贴地）\n      var seed = opt.seed || 0;')
n1 = s.count('\n      add(g, '); n2 = s.count('\n        add(g, ')
s = s.replace('\n      add(g, ', '\n      add(body, ').replace('\n        add(g, ', '\n        add(body, ')
assert n1 == 4 and n2 == 16, (n1, n2)
rep('      var head = grp(g, 0, HEAD_Y, 0);', '      var head = grp(body, 0, HEAD_Y, 0);')
# ④ 男式衬衫下摆外扩收窄
rep('        add(body, cyl(0.170, 0.186, 0.16, 16, true), mTop, 0, 0.848, 0, 1, 1, 0.80);',
    '        add(body, cyl(0.170, 0.176, 0.16, 16, true), mTop, 0, 0.848, 0, 1, 1, 0.80);   // v4.9：下摆外扩 0.186→0.176（收窄侧视衣摆）')

# ③ 臂/腿/步态整段替换
a = s.index('      // ---------- 臂（肩部转动轴 Group：肩头 + 袖 + 前臂/手）----------')
b = len(s)
NEW = r'''      // ---------- 臂（v4.9 关节化：肩轴 Group → 肩球+上臂袖；肘轴子 Group → 前臂+手）----------
      var arms = [], elbows = [];
      [-1, 1].forEach(function(sx){
        var ag = grp(body, sx * SH_X, SH_Y - 0.016, 0);
        add(ag, sph(shR * 0.94, 8, 6), mTop, sx * 0.002, 0.004, 0, 1.0, 0.98, 0.96);
        var elY = longSleeve ? -0.26 : -0.185;             // 肘轴：长袖在 0.26，短袖在 0.185
        var eg = grp(ag, 0, elY, 0);
        if (longSleeve){
          // 长袖衬衫：上臂袖（肩轴内）+ 前臂袖（肘轴内）+ 肘头圆补
          add(ag, cyl(0.050, 0.046, 0.26, 8), mTop, 0, -0.130, 0);
          add(eg, cyl(0.044, 0.039, 0.22, 8), mTop, 0, -0.352 - elY, 0);
          add(eg, sph(0.044, 8, 6), mTop, 0, 0, 0, 1.0, 0.90, 1.0);
        } else {
          // 短袖：袖筒（肩轴内）+ 前臂（肘轴内，肤色）+ 肘头圆补
          add(ag, cyl(fem ? 0.042 : 0.049, fem ? 0.040 : 0.046, fem ? 0.150 : 0.175, 8), mTop, 0, fem ? -0.085 : -0.098, 0);
          add(eg, cyl(0.040, 0.031, 0.30, 8), mSkin, 0, -0.325 - elY, 0);
          add(eg, sph(fem ? 0.038 : 0.040, 8, 6), mSkin, 0, 0, 0, 1.0, 0.92, 1.0);
        }
        // 手：掌 + 指 + 拇指（挂肘轴，随肘摆）
        add(eg, sph(0.036, 6, 4), mSkin, 0, -0.510 - elY, 0.002, 0.60, 1.12, 0.90);
        add(eg, sph(0.030, 6, 4), mSkin, 0, -0.556 - elY, 0.004, 0.58, 1.00, 0.84);
        add(eg, sph(0.014, 5, 3), mSkin, 0, -0.502 - elY, 0.024, 0.82, 1.50, 0.82, 0.24);
        elbows.push(eg); arms.push(ag);
      });

      // ---------- 腿（v4.9 关节化：髋轴 Group → 大腿；膝轴子 Group → 小腿+膝头+袜+鞋）----------
      var legs = [], knees = [];
      [-1, 1].forEach(function(sx){
        var lg = grp(g, sx * (fem ? 0.078 : 0.080), HIP_Y, 0);
        var knY = fem ? -0.400 : -0.430;                   // 膝轴高度（离髋）
        var kg = grp(lg, 0, knY, 0);
        if (fem){
          // 裙下：大腿（髋轴，肤色）→ 膝轴：小腿（肤色）+ 膝头圆补 + 短袜 + 鞋
          add(lg, cyl(0.070, 0.050, 0.40, 8), mSkin, 0, -0.200, 0);
          add(kg, cyl(0.050, 0.033, 0.31, 8), mSkin, 0, -0.500 - knY, 0);
          add(kg, sph(0.047, 8, 6), mSkin, 0, 0, 0, 1.0, 0.94, 1.0);
          // 短袜（踝上）
          add(kg, cyl(0.0365, 0.034, 0.105, 8), mSock, 0, -0.688 - knY, 0);
          add(kg, sph(0.038, 8, 4), mSock, 0, -0.742 - knY, 0, 1.0, 0.70, 1.0);
        } else {
          // 西裤：大腿（髋轴）+ 膝轴：小腿 + 膝头圆补
          add(lg, cyl(0.082, 0.070, 0.44, 8), mBot, 0, -0.215, 0);
          add(kg, cyl(0.070, 0.054, 0.37, 8), mBot, 0, -0.598 - knY, 0);
          add(kg, sph(0.068, 8, 6), mBot, 0, 0, 0, 1.0, 0.88, 1.0);
        }
        // 鞋：后跟 + 鞋面（前掌拉长）+ 鞋底（随膝轴）
        add(kg, sph(0.044, 6, 4), mShoe, 0, -0.784 - knY, -0.018, 0.90, 1.06, 0.98);
        add(kg, sph(0.046, 12, 5), mShoe, 0, -0.794 - knY, 0.032, 0.90, 0.82, 1.92);
        add(kg, cyl(0.048, 0.048, 0.020, 14), mShoe, 0, -0.850 - knY, 0.030, 0.92, 1, 2.02);
        if (fem){
          // 玛丽珍搭扣带
          add(kg, bx(0.090, 0.012, 0.016), mShoe, 0, -0.784 - knY, 0.058);
        }
        knees.push(kg); legs.push(lg);
      });

      var tall = fem ? 0.962 : (seed % 3 === 0 ? 1.022 : 1.0);
      g.scale.setScalar(tall);
      g.userData.walk = { legs: legs, arms: arms, head: head, knees: knees, elbows: elbows, body: body };
      g.userData.ped = { v: 49, fem: fem, hair: hairStyle, long: longSleeve, tall: tall, rig: 'joint49' };
      parent.add(g); return g;
    }
    // ===== v4.9 关节化步态：髋摆 + 摆动腿屈膝抬脚（过摆期屈、落步前伸直）+ 肘屈 + 躯干起伏/前倾/反向扭肩 + 头稳 =====
    function walkSwing(g, phase, amp, opt){
      var w = g && g.userData && g.userData.walk; if (!w) return;
      var A = amp == null ? 0.52 : amp;
      var run = !!(opt && opt.run);
      var s = Math.sin(phase);
      var gain = Math.min(1.35, A / 0.55);
      var hip = s * A;
      w.legs[0].rotation.x = hip; w.legs[1].rotation.x = -hip;
      if (w.knees){
        // 正 = 小腿向后收（屈膝）。腿0 在 phase∈(0.55π,1.55π) 过摆抬脚，峰值 ~1.05π（腿正从后往前收），落步前（1.55π）伸直
        var kb = (run ? 1.05 : 0.80) * gain;
        w.knees[0].rotation.x = 0.04 + Math.max(0, Math.sin(phase - 0.55 * Math.PI)) * kb;
        w.knees[1].rotation.x = 0.04 + Math.max(0, Math.sin(phase - 1.55 * Math.PI)) * kb;
      }
      // 臂与同侧腿反相（左腿后摆 ↔ 左臂前摆）；肘微屈、前摆时更屈
      var ab = A * 0.62;
      w.arms[0].rotation.x = -s * ab; w.arms[1].rotation.x = s * ab;
      if (w.elbows){
        var eb = run ? 1.35 : 1.0;
        w.elbows[0].rotation.x = -(0.24 + Math.max(0, -s) * 0.50) * eb;
        w.elbows[1].rotation.x = -(0.24 + Math.max(0, s) * 0.50) * eb;
      }
      if (w.body){
        var b = w.body;
        b.position.y = 0.014 * Math.cos(phase * 2) + (run ? 0.008 : 0);      // 双腿并拢时最高、开步最低
        b.rotation.x = (run ? 0.085 : 0.045) + Math.abs(s) * 0.012;           // 行进前倾，跑更明显
        b.rotation.y = -s * (run ? 0.13 : 0.09);                               // 肩与髋反向扭转
        b.rotation.z = s * 0.022;                                              // 重心左右轻移
      }
      w.head.rotation.x = -(run ? 0.055 : 0.03) + Math.sin(phase * 2) * 0.012; // 稳住视线，随步轻点
      w.head.rotation.y = Math.sin(phase * 0.5) * 0.05;
      w.head.rotation.z = -s * 0.012;
    }
    // ===== v4.9 站定待机：呼吸起伏 + 重心轻移 + 转头张望 + 肘微屈（替代四肢硬归零）=====
    function pedIdle(g, t, seed){
      var w = g && g.userData && g.userData.walk; if (!w) return;
      var ph = (seed || 0) * 1.7, br = Math.sin(t * 1.6 + ph);
      w.legs[0].rotation.x = 0; w.legs[1].rotation.x = 0;
      if (w.knees){ w.knees[0].rotation.x = 0.02; w.knees[1].rotation.x = 0.02; }
      w.arms[0].rotation.x = 0.03 + br * 0.015; w.arms[1].rotation.x = -0.03 - br * 0.015;
      if (w.elbows){ w.elbows[0].rotation.x = -(0.10 + br * 0.03); w.elbows[1].rotation.x = -(0.10 + br * 0.03); }
      if (w.body){
        w.body.position.y = br * 0.005;
        w.body.rotation.x = 0.012 + br * 0.004;
        w.body.rotation.y = Math.sin(t * 0.55 + ph) * 0.06;
        w.body.rotation.z = Math.sin(t * 0.8 + ph) * 0.018;
      }
      w.head.rotation.x = -0.008; w.head.rotation.y = Math.sin(t * 0.5 + ph) * 0.22; w.head.rotation.z = Math.sin(t * 0.9 + ph) * 0.02;
    }
    if (typeof window !== 'undefined'){ window.__pedWalk = walkSwing; window.__pedIdle = pedIdle; }
'''
s = s[:a] + NEW + s[b:]
io.open(p, 'w', encoding='utf-8').write(s)
print('ped_v49 written', len(s.encode('utf-8')), 'body-adds', n1, n2)