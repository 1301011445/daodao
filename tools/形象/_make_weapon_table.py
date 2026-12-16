# -*- coding: utf-8 -*-
import os, json, io
from PIL import Image
bd = r'F:\Daodao\src\桌面分身\_bundle'
names = ['橘猫少年','白兔少女','狐狸少女','熊猫少女','恐龙少女','企鹅少年','蓝发少女','黑发少年','银发剑客','魔法师少女','古风少女','机械少年','白衫少年','青衫少女']
chars = []
for i, nm in enumerate(names):
    p = os.path.join(bd, 'face_%d.png' % i)
    im = Image.open(p); w, h = im.size
    # 锚点初值：右手握持点估在 右缘内缩 14%、高 55%（正面站姿，手掌高度约在腰胯之间）；待目检标定
    ax = round(w * 0.86); ay = round(h * 0.55)
    chars.append({'id': i, 'name': nm, 'img': 'face_%d.png' % i, 'size': [w, h],
                  'hand_anchor': [ax, ay], 'anchor_calibrated': False})
weapons = [
  {'id': 'sword', 'name': '长剑', 'len_px': 150, 'grip': 'one_hand', 'layer': 'front_hand', 'states': ['idle', 'swing']},
  {'id': 'brush', 'name': '毛笔', 'len_px': 90, 'grip': 'one_hand', 'layer': 'front_hand', 'states': ['idle', 'write']},
  {'id': 'fan', 'name': '折扇', 'len_px': 70, 'grip': 'one_hand', 'layer': 'front_hand', 'states': ['idle', 'open']},
  {'id': 'ruler', 'name': '戒尺', 'len_px': 80, 'grip': 'one_hand', 'layer': 'front_hand', 'states': ['idle', 'tap']},
]
d = {'schema': 'dao.weapon.v1', 'updated': '2026-12-17', 'note': '第一版设计稿，锚点为估算初值待标定；尚未接 pet.cs',
     'weapons': weapons, 'characters': chars}
os.makedirs(r'F:\Daodao\武器系统', exist_ok=True)
io.open(r'F:\Daodao\武器系统\武器表.json', 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
print('WROTE', len(chars), 'chars', len(weapons), 'weapons')
print([c['size'] for c in chars[:4]])
