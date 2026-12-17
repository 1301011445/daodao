# -*- coding: utf-8 -*-
"""武器系统第2轮 判据（v2）：在 v1 六项之上，检查刀剑神域式（熟练度/剑技槽≤3/EX-Mod≤4/双持资格）与神秘复苏式（鬼器必须有规律与代价）。"""
import os, io, json, sys, shutil
from PIL import Image
P = r'F:\Daodao\武器系统\武器表.json'
BD = r'F:\Daodao\src\桌面分身\_bundle'
d = json.load(io.open(P, encoding='utf-8'))
res = []
def rec(k, ok, msg):
    res.append(ok); print('%s|%s|%s' % (k, 'PASS' if ok else 'FAIL', msg))
wl = d.get('weapons', []); cs = d.get('characters', [])
rec('W1', d.get('schema') == 'dao.weapon.v2' and len(wl) == 6 and len(cs) == 14,
    'schema=%s weapons=%d characters=%d' % (d.get('schema'), len(wl), len(cs)))
rec('W2', len(set(w['id'] for w in wl)) == len(wl) and all(w.get('states') and w.get('layer') in ('front_hand', 'back_hand') for w in wl),
    '武器 id 唯一、states 非空、layer 合法：' + ','.join(w['id'] for w in wl))
rec('W3', all(isinstance(w.get('equipped_skills'), list) and len(w['equipped_skills']) <= 3 for w in wl),
    '剑技槽 ≤3（长剑已装 %d）' % len([w for w in wl if w['id'] == 'sword'][0]['equipped_skills']))
rec('W4', all(isinstance(w.get('ex_mods'), list) and len(w['ex_mods']) <= 4 for w in wl), 'EX-Mod ≤4/把')
rec('W5', all(w.get('proficiency', {}).get('level', 0) >= 1 and w.get('weapon_level', 0) >= 1 and w.get('transform_slots', {}).get('locked', 0) >= 0 for w in wl),
    '熟练度与武器等级两轨字段齐全、转换槽存在')
ghost = [w for w in wl if w.get('category') == 'ghost' or w.get('special')]
rec('W6', len(ghost) == 2 and all(w.get('rule') and w.get('cost') for w in ghost),
    '鬼器 %d 件（%s）都有明确规律 rule 与代价 cost' % (len(ghost), ','.join(w['name'] for w in ghost)))
rec('W7', sum(1 for c in cs if c.get('dual_wield_capable')) == 1 and [c['name'] for c in cs if c.get('dual_wield_capable')] == ['银发剑客'],
    '双持资格仅授予 1 人：银发剑客（对应桐人二刀流）')
ok8 = all(0.05 * c['size'][0] <= c['hand_anchor'][0] <= 0.95 * c['size'][0] and 0.05 * c['size'][1] <= c['hand_anchor'][1] <= 0.95 * c['size'][1] for c in cs)
rec('W8', ok8, '14 角色握持锚点在图片内且留边 5%')
ok9 = True
for c in cs:
    p = os.path.join(BD, c['img'])
    if not os.path.exists(p) or list(Image.open(p).size) != list(c['size']): ok9 = False
rec('W9', ok9, '14 张 face 文件存在且 size 与实测一致')
mh = min(c['size'][1] for c in cs)
rec('W10', all(0 < w['len_px'] <= 0.6 * mh for w in wl), '武器长度 max=%d ≤ 0.6×最矮角色(%d)=%d' % (max(w['len_px'] for w in wl), mh, int(0.6 * mh)))
rec('W11', all(not c.get('anchor_calibrated') for c in cs) and '待标定' in d.get('note', ''), '14 角色锚点均显式标待标定')
print('WEAPON|n=%d|pass=%d|fail=%d|%s' % (len(res), sum(res), len(res) - sum(res), 'PASS' if all(res) else 'FAIL'))
sys.exit(0 if all(res) else 1)
