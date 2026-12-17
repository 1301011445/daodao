# -*- coding: utf-8 -*-
import io, json, os, shutil
P = r'F:\Daodao\武器系统\武器表.json'
bak = r'F:\Daodao\武器系统\_bak_武器表_v4.json'
if not os.path.exists(bak): shutil.copyfile(P, bak)
d = json.load(io.open(P, encoding='utf-8'))
d['schema'] = 'dao.weapon.v5'
d['updated'] = '2026-12-17'
d['note'] = '第3轮（怪物猎人斩味 + 黑神话棍势 + 艾尔登战灰 + 诡秘封印物 + 凡人法宝 + 海贼王名刀品阶 + 死神始解卍解 + 鬼灭日轮刀赫刀）设计稿：新增 blade_rank/release_stages/blade_color/special_state；锚点仍估算待标定，尚未接 pet.cs'
for w in d['weapons']:
    w['blade_rank'] = None
    w['release_stages'] = []
    w['release_phrase'] = ''
    w['blade_color'] = ''
    w['special_state'] = None
sw = [w for w in d['weapons'] if w['id'] == 'sword'][0]
sw['blade_rank'] = '大快刀二十一工'
sw['release_stages'] = ['始解', '卍解']
sw['release_phrase'] = '长歌，始解；长歌·万刃归宗，卍解'
sw['blade_color'] = '黑'
sw['special_state'] = {'name': '赫刀', 'trigger': '刀身温度骤升，或两把日轮刀相击', 'effect': '灼烧伤口、抑制再生'}
br = [w for w in d['weapons'] if w['id'] == 'brush'][0]
br['blade_rank'] = '快刀'
rl = [w for w in d['weapons'] if w['id'] == 'ruler'][0]
rl['blade_rank'] = '良快刀'
d['systems'].update({'blade_rank_rule': '海贼王名刀四等：无上大快刀/大快刀/良快刀/快刀（无上12工、大快刀21工、良快刀50工、业物若干），越稀有越强',
                     'release_rule': '死神斩魄刀：知其名得始解（有解放语），降服剑灵得卍解（形态与能力质变，需多年修炼）',
                     'blade_state_rule': '鬼灭日轮刀：常态按主人属性变色，极端条件升为赫刀（灼伤/抑再生）'})
io.open(P, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
print('v5 WROTE')
