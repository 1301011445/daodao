# -*- coding: utf-8 -*-
# v4.5 建筑重构：读 v44 → 插入 Arch 建筑构件库（「手办质感 · 商业级」），重写：
#   ① 雨隘牌坊（须弥座/抱鼓石/金匾/斗拱/瓦顶翘檐/角灯），并从 Bake.rain 的 busy 名单里放出来 → 合批
#   ② 乡道 5 村舍（石基/木柱/双坡瓦顶/三角山墙/木格窗/春联/玉米串/烟囱）
#   ③ 城镇 14 铺面（勒脚/线脚/檐口女儿墙/橱窗+门+条纹遮阳篷+招牌/阳台/空调外机/落水管/屋顶水箱）
#   ④ 学校教学楼（台基/壁柱/12 间窗/三层外廊栏杆/门厅雨棚柱/玻璃门/三级台阶/校名牌/红幅）
#   ⑤ 城市 18 塔楼（裙楼+玻璃带+入口雨棚/共享幕墙贴图按 uv 缩放/四角肋+竖向肋/退台冠/设备/天线/障碍灯/招牌）
#   ⑥ 祠堂（Lathe 凹曲重檐庑殿顶 + 翘角 + 斗拱 + 彩画额枋 + 正脊鸱吻宝顶；两侧梢间格扇槛窗）
#   所有建筑先局部搭建再 flatten 到 root → Bake.zone 整场按材质合并（细节多、draw call 不涨）
#   ⑦ 标题 v4.5
import io, hashlib, os
D = '/home/user/道/游戏/建筑重构_v45_20261221/'
S = '/home/user/Doubao/chats/38460479976583170/道副本游戏/'
s = io.open(S + '万象世界_v44.html', encoding='utf-8').read()
ARCH = io.open(D + '_arch_v45.js', encoding='utf-8').read()

def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:120])
    s = s.replace(old, new)

def cut(a, b, new):
    """把 [a, b) 之间的内容整段换成 new（a 必须唯一，b 取 a 之后第一次出现）"""
    global s
    assert s.count(a) == 1, ('a', s.count(a), a[:100])
    i = s.find(a); j = s.find(b, i + len(a))
    assert j > i, ('b', b[:100])
    s = s[:i] + new + s[j:]

# ============ 2) 雨隘牌坊 ============
cut("  // ---------- 牌坊门 ----------\n", "  // ---------- 三盏灯笼 ----------\n",
    "  // ---------- 牌坊门（v4.5 重构：须弥座+抱鼓石+金匾+斗拱+瓦顶翘檐；构件在 Arch 定义后由 Arch.gateBuild 补建） ----------\n"
    "  var gate = new THREE.Group();\n"
    "  gate.position.set(0, 0, -34);\n"
    "  scene.add(gate);\n\n")
# 放开 gate 合批：gate 只做整体 group 平移 + 材质 emissiveIntensity 调整，合批后仍挂在 gate 下 → 动画不变
rep("markBusy(hero, busy); markBusy(sprite, busy); markBusy(mountSprite, busy); markBusy(shadow, busy); markBusy(gate, busy);",
    "markBusy(hero, busy); markBusy(sprite, busy); markBusy(mountSprite, busy); markBusy(shadow, busy);")

# ============ 3) 乡道村舍 ============
cut("      var houses = [[-10, -8, 6, 4.4, 5],", "      [[-6,-16],[8,-24],[-11,-40]].forEach(", "      Arch.country(root);   // v4.5：5 栋村舍重构\n")

# ============ 4) 城镇铺面 ============
cut("      var cols = [0xd9cfc0, 0xc7d2dc, 0xe3d3c2, 0xbfc9b7, 0xd8c3c9];", "      for (i = 0; i < 8; i++){\n        var lz = 6 - i * 9, ls = i % 2 ? 1 : -1;",
    "      Arch.town(root);   // v4.5：14 间铺面重构（勒脚/线脚/橱窗/遮阳篷/招牌/阳台/空调/落水管/女儿墙）\n")

# ============ 5) 学校教学楼 ============
cut("      var b = grp(root, 0, 0, -36);\n", "      put(root, new G.CylinderGeometry(0.07, 0.1, 9, 8)", "      Arch.school(root);   // v4.5：教学楼重构\n")

# ============ 6) 城市塔楼 ============
cut("      var c = document.createElement('canvas'); c.width = 64; c.height = 64;", "      put(root, new G.BoxGeometry(11, 0.05, 160), mat(0x24272c), 0, 0.04, -24);",
    "      Arch.city(root);   // v4.5：18 座塔楼重构（裙楼/幕墙/竖肋/退台冠/天线/招牌）\n")

# ============ 7) 祠堂屋顶 + 格扇 ============
cut("      var roof1 = put(root, new G.ConeGeometry(10.0, 2.6, 4)", "      // 匾额（金字）\n",
    "      Arch.templeRoof(root, 0, -15.1);   // v4.5：凹曲重檐庑殿顶\n"
    "      Arch.templeDoor(root);             // v4.5：两侧梢间格扇槛窗\n")

# ============ 8) 插入 Arch 构件库（World 闭包内、场景函数之前；放最后做，避免锚点与库里同名文本冲突）============
rep("    // ---------- 1. 山川 ----------\n", ARCH +
    "\n    // v4.5：牌坊构件在 Arch 就绪后补建（gate 已在脚本顶层建好并加进 scene）\n"
    "    try { Arch.gateBuild(gate); } catch(e){ if (window.console) console.warn('[Arch.gate]', e); }\n"
    "\n    // ---------- 1. 山川 ----------\n")

# ============ 9) 标题 ============
rep('<title>道 · 万象世界 v4.4（专业化 · ', '<title>道 · 万象世界 v4.5（建筑重构 · 手办质感商业级建筑 · 城镇14铺面/学校教学楼/城市18塔楼/乡道5村舍/祠堂重檐庑殿/雨隘牌坊 · 专业化 · ')

io.open(S + '万象世界_v45.html', 'w', encoding='utf-8').write(s)
io.open(S + '万象世界.html', 'w', encoding='utf-8').write(s)
b = s.encode('utf-8'); print('v45', len(b), hashlib.md5(b).hexdigest())
for k in ['var Arch = (function(){', 'Arch.town(root);', 'Arch.school(root);', 'Arch.city(root);', 'Arch.country(root);', 'Arch.templeRoof(root, 0, -15.1);',
          'Arch.templeDoor(root);', 'Arch.gateBuild(gate);', 'function shop(', 'function cityTower(', 'function countryHouse(', 'function templeRoof(', 'markBusy(gate, busy)']:
    print(' ', k, s.count(k))