# -*- coding: utf-8 -*-
import io, json, os, shutil
P = r'F:\Daodao\武器系统\武器表.json'
bak = r'F:\Daodao\武器系统\_bak_武器表_v2.json'
if not os.path.exists(bak): shutil.copyfile(P, bak)
d = json.load(io.open(P, encoding='utf-8'))
d['schema'] = 'dao.weapon.v3'
d['updated'] = '2026-12-17'
d['note'] = '第3轮（怪物猎人斩味 + 黑神话棍势 + 艾尔登法环战灰）设计稿：新增 sharpness 锋利度、stance 架势、charge 蓄力层级、weapon_art 战灰槽（可替换/唯一）；锚点仍估算待标定，尚未接 pet.cs'
for w in d['weapons']:
    ghost = w.get('special') or w.get('category') == 'ghost'
    w['sharpness'] = None if ghost else {'value': 100, 'max': 100, 'tiers': ['红', '橙', '黄', '绿'], 'whetstone': True}
    w['stances'] = []
    w['charge'] = {'levels': 0}
    # 战灰：普通武器可换、鬼器唯一固定
    if ghost:
        w['weapon_art'] = {'id': w['id'] + '_art', 'replaceable': False, 'fp_cost': 0, 'unique': True}
    else:
        w['weapon_art'] = {'id': w['id'] + '_art', 'replaceable': True, 'fp_cost': 12, 'unique': False}
sw = [w for w in d['weapons'] if w['id'] == 'sword'][0]
sw['stances'] = ['pi', 'li', 'chuo']       # 劈/立/戳
sw['charge'] = {'levels': 4}               # 0-3 段（黑神话棍势四层）
sw['sharpness'] = {'value': 100, 'max': 100, 'tiers': ['红', '橙', '黄', '绿'], 'whetstone': True}
br = [w for w in d['weapons'] if w['id'] == 'brush'][0]
br['charge'] = {'levels': 2}
d['systems'] = {'sharpness_rule': '攻击消耗锋利度，掉档降伤并被弹开；砥石恢复',
                'stance_rule': '同武器多架势，只换重击形态；轻击累积棍势、重击消耗',
                'art_rule': '战灰可替换但受武器种限制；鬼器唯一战技不可换'}
io.open(P, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
print('v3 WROTE')
