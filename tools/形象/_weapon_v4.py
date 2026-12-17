# -*- coding: utf-8 -*-
import io, json, os, shutil
P = r'F:\Daodao\武器系统\武器表.json'
bak = r'F:\Daodao\武器系统\_bak_武器表_v3.json'
if not os.path.exists(bak): shutil.copyfile(P, bak)
d = json.load(io.open(P, encoding='utf-8'))
d['schema'] = 'dao.weapon.v4'
d['updated'] = '2026-12-17'
d['note'] = '第3轮（怪物猎人斩味 + 黑神话棍势 + 艾尔登法环战灰 + 诡秘之主封印物 + 凡人修仙传法宝）设计稿：新增 sharpness/stances/charge/weapon_art、品阶 tier、本命 bound、灵石驱动、封印物 seal_class/编号/负面/保管；锚点仍估算待标定，尚未接 pet.cs'
tiers = {'sword': '法器', 'brush': '法器', 'fan': '法器', 'ruler': '灵器', 'scissors': '封印物', 'nail': '法宝'}
for w in d['weapons']:
    ghost = w.get('special') or w.get('category') == 'ghost'
    w['tier'] = tiers.get(w['id'], '法器')
    w['bound'] = (w['id'] == 'sword')     # 本命：可祭炼绑定，飞剑类
    w['resource'] = {'type': '灵石', 'per_use': 0 if ghost else 1}
    if ghost:
        w['seal_class'] = '2级' if w['id'] == 'scissors' else '1级'
        w['seal_code'] = '2-102' if w['id'] == 'scissors' else '1-004'
        w['downside'] = ('情绪渐躁、易怒，周期性使周围思维凝固' if w['id'] == 'scissors' else '血温下降、体温偏低，需贴身保管于黄金匣')
        w['containment'] = '黄金匣密封，非任务不得取出'
    else:
        w['seal_class'] = None; w['seal_code'] = None; w['downside'] = ''; w['containment'] = ''
d['systems'].update({'tier_rule': '法器<灵器<法宝<灵宝<仙器，品阶越高附加属性越多',
                     'seal_rule': '封印物按 0/1/2/3 级编号；等级越高副作用越强、须相应权限申请与保管；负面效果与使用次数无关',
                     'bound_rule': '本命法宝需祭炼绑定，可随主人成长（凡人修仙传 青竹蜂云剑）'})
io.open(P, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
print('v4 WROTE')
