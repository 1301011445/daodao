# -*- coding: utf-8 -*-
import io, json, os, shutil
P = r'F:\Daodao\武器系统\武器表.json'
bak = r'F:\Daodao\武器系统\_bak_武器表_v6.json'
if not os.path.exists(bak): shutil.copyfile(P, bak)
d = json.load(io.open(P, encoding='utf-8'))
d['schema'] = 'dao.weapon.v7'
d['updated'] = '2026-12-17'
d['note'] = '第5轮（斗罗大陆武魂魂环魂骨 / 只狼忍义手与不死斩 / 全职高手千机伞 / Fate宝具乖离剑 / 塞尔达大师之剑耐久）设计稿：新增 soul_rings、prosthetic、forms、noble_phantasm、durability 字段与 6 件新武器；锚点仍估算待标定，尚未接 pet.cs'
for w in d['weapons']:
    w['soul_rings'] = None
    w['prosthetic'] = None
    w['forms'] = None
    w['noble_phantasm'] = None
    w['durability'] = None
sw = [w for w in d['weapons'] if w['id'] == 'sword'][0]
sw['noble_phantasm'] = {'name': '天地乖离开辟之星', 'rank': 'EX', 'type': '对界', 'range': '1~99', 'note': '神造兵装，不可复制/投影'}
base = {'category': '', 'len_px': 100, 'grip': 'one_hand', 'layer': 'front_hand', 'states': ['idle', 'strike'], 'proficiency': {'level': 1, 'exp': 0}, 'equipped_skills': [],
    'weapon_level': 1, 'ex_mods': [], 'transform_slots': {'total': 1, 'locked': 0}, 'sp_cost': 0, 'cooldown_ms': 1200,
    'special': False, 'dual_wield': False, 'rule': '', 'cost': '', 'tier': '法器', 'bound': False, 'resource': {'type': '魂力', 'per_use': 1},
    'seal_class': None, 'seal_code': None, 'downside': '', 'containment': '',
    'sharpness': {'value': 100, 'max': 100, 'tiers': ['红', '橙', '黄', '绿'], 'whetstone': False}, 'stances': [], 'charge': {'levels': 0},
    'weapon_art': {'id': '', 'replaceable': True, 'fp_cost': 0, 'unique': False}, 'blade_rank': None, 'release_stages': [], 'release_phrase': '', 'blade_color': '', 'special_state': None,
    'burden': None, 'flame': None, 'spirit_sword': None, 'sentient': False, 'backfire': '', 'mobility_gear': None, 'reverse_blade': False, 'oath': '',
    'soul_rings': None, 'prosthetic': None, 'forms': None, 'noble_phantasm': None, 'durability': None}
def add(**kw):
    w = dict(base); w.update(kw); w['weapon_art'] = dict(w['weapon_art']); w['weapon_art']['id'] = w['id'] + '_art'; w['weapon_art']['fp_cost'] = w.get('fp_cost', 0); w.pop('fp_cost', None); d['weapons'].append(w)
add(id='haotianchui', name='昊天锤', category='wuhun', len_px=120, rule='天下第一器武魂，力量爆发强、克制大部分器武魂', cost='魂力消耗高',
    tier='灵器', resource={'type': '魂力', 'per_use': 2},
    soul_rings={'count': 9, 'colors': ['白（十年）', '黄（百年）', '紫（千年）', '黑（万年）', '红（十万年）'], 'note': '每十级需猎杀魂兽吸收一枚魂环，年限越高魂技越强'},
    charge={'levels': 2}, stances=['zhong'])
add(id='kusabimaru', name='楔丸', category='sekiro', len_px=95, rule='主刀，左臂忍义手可挂忍具（手里剑/爆竹/吹火筒/忍斧/锈丸/指哨），抓钩可上高台', cost='忍具耗纸人（形代），上限 15→20 且可同时装 3 件',
    tier='法器', resource={'type': '纸人', 'per_use': 1},
    prosthetic={'slots': 3, 'resource': '纸人', 'max_emblems': [15, 20], 'grapple': True, 'tools': ['手里剑', '爆竹', '吹火筒', '忍斧', '锈丸', '指哨']})
add(id='mortal_blade', name='不死斩·拜泪', category='sekiro', len_px=110, rule='红刃不死斩，可斩杀楔丸杀不死的存在', cost='拔刀者殒命（需回生之力才能持刀）；每次攻击耗大量纸人',
    tier='灵器', resource={'type': '纸人', 'per_use': 4}, charge={'levels': 1})
add(id='open_gate', name='不死斩·开门', category='sekiro', len_px=110, rule='黑刃不死斩，可开启黄泉之门', cost='开门须献龙胤之血；不会取使用者性命，可被常人转手',
    tier='灵器', resource={'type': '龙胤之血', 'per_use': 3})
add(id='qianjisan', name='千机伞', category='esports', len_px=110, rule='自制银武，形态无冷却切换：矛/盾/步枪/太刀/战镰/法杖/忍刀/东方棍/骑士剑/双剑/爪/大剑 12 形态，每形态打一个技能', cost='形态切换需手动操作、消耗材料自制升级',
    tier='灵器', resource={'type': '耐久', 'per_use': 0}, forms={'count': 12, 'list': ['盾', '战矛', '步枪', '太刀', '战镰', '法杖', '忍刀', '东方棍', '骑士剑', '双剑', '爪', '大剑'], 'switch_cooldown_ms': 0, 'silver': True})
add(id='master_sword', name='大师之剑', category='zelda', len_px=100, rule='王泪：基础攻击 30，遇瘴气 45、遇魔王 60 且不掉耐久；满血可发剑光', cost='耐久 40，损坏沉睡 10 分钟恢复（余料 +25 耐久不恢复）',
    tier='灵器', resource={'type': '耐久', 'per_use': 1},
    durability={'attack': 30, 'attack_gloom': 45, 'attack_ganon': 60, 'base': 40, 'bonus_fuse': 25, 'broken_cooldown_s': 600, 'fuse': True})
d['systems'].update({'soul_ring_rule': '斗罗：每十级吸一枚魂环，共 9 环，年限越高越强；魂骨 6 部位（头/躯干/四肢）各带一技不可叠加',
                     'prosthetic_rule': '只狼：义手可装 3 件忍具，用一次耗纸人；不死斩拔刀须有回生之力',
                     'form_switch_rule': '全职高手：自制武器可多形态无冷却切换，但操作门槛高',
                     'noble_phantasm_rule': 'Fate：宝具分等级 E~EX 与类别 对人/对军/对城/对界，神造兵装不可复制',
                     'durability_rule': '塞尔达：武器有耐久，坏了沉睡冷却；特定敌人面前觉醒加攻'})
io.open(P, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
print('v7 WROTE weapons=%d' % len(d['weapons']))
