# -*- coding: utf-8 -*-
import io, json
P = r'F:\Daodao\武器系统\武器表.json'
d = json.load(io.open(P, encoding='utf-8'))
ios = r'F:\Daodao\武器系统\_bak_武器表_v1.json'
import os, shutil
if not os.path.exists(ios): shutil.copyfile(P, ios)
d['schema'] = 'dao.weapon.v2'
d['updated'] = '2026-12-17'
d['note'] = '第2轮（刀剑神域 + 神秘复苏）设计稿：新增熟练度/武器等级两轨、剑技槽≤3、EX-Mod≤4、转换槽、双持资格、鬼器规律与代价；锚点仍为估算初值待标定，尚未接 pet.cs'
for w in d['weapons']:
    w['category'] = 'blade' if w['id'] == 'sword' else ('brush' if w['id'] == 'brush' else ('fan' if w['id'] == 'fan' else 'ruler'))
    w['proficiency'] = {'level': 1, 'exp': 0}
    w['equipped_skills'] = []
    w['weapon_level'] = 1
    w['ex_mods'] = []
    w['transform_slots'] = {'total': 2, 'locked': 1}
    w['sp_cost'] = 10
    w['cooldown_ms'] = 800
    w['rule'] = ''
    w['special'] = False
    w['dual_wield'] = False
# 刀剑神域式：长剑带三招剑技示例与 4 条 EX-Mod 上限
sw = [w for w in d['weapons'] if w['id'] == 'sword'][0]
sw['equipped_skills'] = ['slash', 'thrust', 'whirl']   # 槽上限 3
sw['ex_mods'] = ['stamina_down']                        # 上限 4
sw['special_rule'] = '双手剑不能配盾；闪避变翻滚'
# 神秘复苏式：鬼器——有明确规律与代价，一次性/时效
d['weapons'].append({'id': 'scissors', 'name': '鬼剪刀', 'category': 'ghost', 'len_px': 60, 'grip': 'one_hand',
    'layer': 'front_hand', 'states': ['idle', 'cut'], 'proficiency': {'level': 1, 'exp': 0}, 'equipped_skills': ['cut_name'],
    'weapon_level': 1, 'ex_mods': [], 'transform_slots': {'total': 1, 'locked': 1}, 'sp_cost': 0, 'cooldown_ms': 3000,
    'special': True, 'dual_wield': False,
    'rule': '须在目标全身照背面写名后剪照片，现实对应者受同等伤害；仅一次一目标',
    'cost': '每剪一次折寿/被灵异盯上，需黄金封存'})
d['weapons'].append({'id': 'nail', 'name': '棺材钉', 'category': 'ghost', 'len_px': 70, 'grip': 'one_hand',
    'layer': 'front_hand', 'states': ['idle', 'seal'], 'proficiency': {'level': 1, 'exp': 0}, 'equipped_skills': ['seal'],
    'weapon_level': 1, 'ex_mods': [], 'transform_slots': {'total': 1, 'locked': 1}, 'sp_cost': 0, 'cooldown_ms': 5000,
    'special': True, 'dual_wield': False,
    'rule': '钉入厉鬼可暂时封锁杀人规律：A 级以下显著，S 级仅数秒',
    'cost': '一次性消耗，需黄金匣封存'})
for c in d['characters']:
    c['dual_wield_capable'] = (c['id'] == 8)   # 银发剑客 = 二刀流资格（对应桐人）
    c['weapons_allowed'] = 'all_except_ghost' if c['id'] != 8 else 'all'
io.open(P, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
print('v2 WROTE weapons=%d' % len(d['weapons']))
