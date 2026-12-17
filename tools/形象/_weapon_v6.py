# -*- coding: utf-8 -*-
import io, json, os, shutil
P = r'F:\Daodao\武器系统\武器表.json'
bak = r'F:\Daodao\武器系统\_bak_武器表_v5.json'
if not os.path.exists(bak): shutil.copyfile(P, bak)
d = json.load(io.open(P, encoding='utf-8'))
d['schema'] = 'dao.weapon.v6'
d['updated'] = '2026-12-17'
d['note'] = '第4轮（斗破苍穹异火+玄重尺 / 剑来本命飞剑 / 火影忍刀七人众 / 进击的巨人立体机动 / 浪客剑心逆刃刀）设计稿：新增 burden/异火 infusion、spirit_sword 本命飞剑、7 把忍刀（含 sentient 反水风险）、mobility_gear、reverse_blade；锚点仍估算待标定，尚未接 pet.cs'
for w in d['weapons']:
    w['burden'] = None
    w['flame'] = None
    w['spirit_sword'] = None
    w['sentient'] = False
    w['backfire'] = ''
    w['mobility_gear'] = None
    w['reverse_blade'] = False
    w['oath'] = ''
sw = [w for w in d['weapons'] if w['id'] == 'sword'][0]
sw['burden'] = {'weight': '重', 'suppress': '压制斗气', 'train_effect': '负重苦修（玄重尺）'}
sw['flame'] = {'name': '青莲地心火', 'rank': 19}
sw['spirit_sword'] = {'type': '本命飞剑', 'born': '自身孕育', 'nerves': ['小天地（笼中雀式）', '化万千剑（井中月式）'], 'risk': '剑碎同伤，修为大跌'}
rl = [w for w in d['weapons'] if w['id'] == 'ruler'][0]
rl['burden'] = {'weight': '极重', 'suppress': '压制斗气', 'train_effect': '玄重尺同款苦修'}
rl['reverse_blade'] = True
rl['oath'] = '不杀之誓：刃在背面，只击不倒'
ninja = [
 ('samehada', '鲛肌', '大刀', 130, True, '削击吞噬查克拉并回复自身/与使用者融合；水量/查克拉够大才能驾驭', '有自我意志；使用者不够强会被刀刺伤，对手查克拉更优时可能反水'),
 ('kubikiribocho', '斩首大刀', '断刀', 140, False, '吸收被斩者血液中的铁自我修复再生', '需要命中出血才有铁可吸'),
 ('nuibari', '缝针', '长刀', 110, False, '细针穿刺敌人，长线一拉把多个敌人缝成一束', '需连续命中同一线'),
 ('kabutowari', '兜割', '钝刀', 90, False, '斧+锤组合：斧砍进防御后锤背砸入，号称击溃一切防御', '需两段动作，慢'),
 ('shibuki', '飞沫', '爆刀', 95, False, '刀背卷轴展开起爆符，接触即爆，爆后自动换新卷轴', '会波及自身'),
 ('hiramekarei', '平目鲽', '双刀', 85, False, '把查克拉储存在刀身，展开后变形为槌或长刀', '消耗储存的查克拉'),
 ('kiba', '雷刀·牙', '双刀', 100, False, '双刀吸收雷电提高攻击力，可当避雷针引雷', '需要雷源'),
]
for (wid, nm, cat, ln, sent, rule, risk) in ninja:
    d['weapons'].append({'id': wid, 'name': nm, 'category': 'ninja', 'len_px': ln, 'grip': 'two_hand' if wid in ('hiramekarei', 'kiba') else 'one_hand',
        'layer': 'front_hand', 'states': ['idle', 'strike'], 'proficiency': {'level': 1, 'exp': 0}, 'equipped_skills': [],
        'weapon_level': 1, 'ex_mods': [], 'transform_slots': {'total': 1, 'locked': 1}, 'sp_cost': 0, 'cooldown_ms': 1500,
        'special': False, 'dual_wield': wid in ('kiba', 'hiramekarei'), 'rule': rule, 'cost': risk,
        'tier': '法宝', 'bound': False, 'resource': {'type': '查克拉', 'per_use': 1}, 'seal_class': None, 'seal_code': None, 'downside': '', 'containment': '',
        'sharpness': {'value': 100, 'max': 100, 'tiers': ['红', '橙', '黄', '绿'], 'whetstone': False}, 'stances': [], 'charge': {'levels': 0},
        'weapon_art': {'id': wid + '_art', 'replaceable': False, 'fp_cost': 0, 'unique': True},
        'blade_rank': None, 'release_stages': [], 'release_phrase': '', 'blade_color': '', 'special_state': None,
        'burden': None, 'flame': None, 'spirit_sword': None, 'sentient': sent, 'backfire': risk if sent else '', 'mobility_gear': None, 'reverse_blade': False, 'oath': ''})
sw['mobility_gear'] = {'name': '立体机动装置', 'gas': '压缩气体气瓶', 'blade': '超硬质钢可换刀片', 'limit': '气瓶耗尽即失去机动'}
d['systems'].update({'burden_rule': '玄重尺式：重器压制斗气，平时负重训练、战时可解封',
                     'flame_rule': '异火榜排名：越靠前越强越难收服，收服后才可用于武器',
                     'spirit_sword_rule': '剑来本命飞剑：自身孕育、与主人境界同涨，剑碎主人同伤',
                     'sentient_blade_rule': '火影忍刀七人众：每把刀有独特异能，鲛肌有意志可能反水',
                     'mobility_rule': '进击的巨人：机动靠气体+锚钩+可换刀片，气瓶有限是硬约束',
                     'reverse_blade_rule': '浪客剑心：逆刃刀刃朝背，不杀之誓'})
io.open(P, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
print('v6 WROTE weapons=%d' % len(d['weapons']))
