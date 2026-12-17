# -*- coding: utf-8 -*-
"""武器系统第8轮 判据（v8）：在 v2 十一项基础上升 schema 到 dao.weapon.v4，加 W12 封印物四件套、W13 品阶/本命/灵石、W14 三系统（斩味/架势/战灰）。"""
import os, io, json, sys
from PIL import Image
P = r'F:\Daodao\武器系统\武器表.json'; BD = r'F:\Daodao\src\桌面分身\_bundle'
d = json.load(io.open(P, encoding='utf-8')); wl = d['weapons']; cs = d['characters']; res = []
def rec(k, ok, msg):
    res.append(bool(ok)); print('%s|%s|%s' % (k, 'PASS' if ok else 'FAIL', msg))
rec('W1', d.get('schema') == 'dao.weapon.v10' and len(wl) == 19 and len(cs) == 14, 'schema=%s weapons=%d characters=%d' % (d.get('schema'), len(wl), len(cs)))
rec('W2', len(set(w['id'] for w in wl)) == 19 and all(w.get('states') and w.get('layer') in ('front_hand', 'back_hand') for w in wl), 'id 唯一/states 非空/layer 合法')
rec('W3', all(len(w.get('equipped_skills') or []) <= 3 and isinstance(w.get('equipped_skills') or [], list) for w in wl), '剑技槽 ≤3（缺省视为空）')
rec('W4', all(len(w.get('ex_mods') or []) <= 4 and isinstance(w.get('ex_mods') or [], list) for w in wl), 'EX-Mod ≤4（缺省视为空）')
rec('W5', all(w.get('proficiency', {}).get('level', 0) >= 1 and w.get('weapon_level', 0) >= 1 and 'transform_slots' in w for w in wl), '熟练度/武器等级两轨字段齐全')
ghost = [w for w in wl if w.get('special')]
rec('W6', len(ghost) == 2 and all(w.get('rule') and w.get('cost') for w in ghost), '鬼器 2 件规律 rule + 代价 cost 齐全')
rec('W7', sum(1 for c in cs if c.get('dual_wield_capable')) == 1, '双持资格仅 1 人（银发剑客）')
ok8 = all(0.05 * c['size'][0] <= c['hand_anchor'][0] <= 0.95 * c['size'][0] and 0.05 * c['size'][1] <= c['hand_anchor'][1] <= 0.95 * c['size'][1] for c in cs)
rec('W8', ok8, '14 角色锚点在图片内且留边 5%')
ok9 = all(os.path.exists(os.path.join(BD, c['img'])) and list(Image.open(os.path.join(BD, c['img'])).size) == list(c['size']) for c in cs)
rec('W9', ok9, '14 张 face 文件存在且 size 一致')
mh = min(c['size'][1] for c in cs)
rec('W10', all(0 < w['len_px'] <= 0.6 * mh for w in wl), '武器长度 max=%d ≤ %d' % (max(w['len_px'] for w in wl), int(0.6 * mh)))
rec('W11', all(c.get('anchor_calibrated') for c in cs) and all(c.get('anchor_method') for c in cs), '锚点 14/14 已标定（网格读数+复核图）')
rec('W12', all(w.get('seal_class') in ('0级', '1级', '2级', '3级') and w.get('seal_code') and w.get('downside') and w.get('containment') for w in ghost),
    '封印物 %s 均有等级/编号/负面/保管要求' % ','.join(w['seal_code'] for w in ghost))
rec('W13', all(w.get('tier') in ('法器', '灵器', '法宝', '灵宝', '仙器', '封印物') and isinstance(w.get('bound'), bool) and w.get('resource', {}).get('type') for w in wl)
    and sum(1 for w in wl if w.get('bound')) == 1, '品阶/本命/资源三字段齐全，本命 1 件（长剑）')
normal = [w for w in wl if not w.get('special') and w.get('category') not in ('ninja', 'wuhun', 'sekiro', 'esports', 'zelda')]
rec('W14', all(w.get('sharpness') and w['sharpness'].get('whetstone') and w.get('charge', {}).get('levels', 0) >= 0 and w.get('weapon_art', {}).get('id') for w in normal)
    and [w for w in normal if w['id'] == 'sword'][0].get('stances') == ['pi', 'li', 'chuo']
    and all(not w['weapon_art'].get('replaceable') for w in ghost),
    '斩味/蓄力/战灰齐全；长剑三架势 劈立戳；鬼器战技不可换')

swp = [w for w in wl if w['id'] == 'sword'][0]
ranks = ('无上大快刀', '大快刀', '大快刀二十一工', '良快刀', '快刀')
rec('W15', swp.get('blade_rank') in ranks and swp.get('release_stages') == ['始解', '卍解'] and swp.get('release_phrase') and swp.get('blade_color') == '黑'
    and (swp.get('special_state') or {}).get('name') == '赫刀' and (swp.get('special_state') or {}).get('trigger')
    and all(w.get('blade_rank') in ranks + (None,) for w in wl),
    '海贼名刀品阶/死神始解卍解/鬼灭赫刀字段齐全（长剑=%s）' % swp.get('blade_rank'))
nin = [w for w in wl if w.get('category') == 'ninja']
s0 = [x for x in wl if x['id'] == 'sword'][0]
r0 = [x for x in wl if x['id'] == 'ruler'][0]
rec('W16', len(nin) == 7 and all(n.get('rule') and n.get('cost') for n in nin) and sum(1 for n in nin if n.get('sentient')) == 1
    and (s0.get('burden') or {}).get('suppress') and (s0.get('flame') or {}).get('rank') and (s0.get('spirit_sword') or {}).get('risk') and (s0.get('mobility_gear') or {}).get('gas')
    and r0.get('reverse_blade') is True and r0.get('oath'),
    '第4轮：忍刀七人众 7 把（鲛肌有意志）+ 玄重尺/异火榜19/本命飞剑/立体机动/逆刃刀')
rk = {x['id']: x for x in wl}
rec('W17', rk['sword'].get('noble_phantasm', {}).get('rank') == 'EX' and rk['sword']['noble_phantasm'].get('type') == '对界'
    and rk['haotianchui'].get('soul_rings', {}).get('count') == 9 and rk['haotianchui']['soul_rings'].get('colors')
    and rk['kusabimaru'].get('prosthetic', {}).get('slots') == 3 and rk['kusabimaru']['prosthetic'].get('grapple')
    and rk['mortal_blade'].get('cost') and rk['open_gate'].get('rule')
    and rk['qianjisan'].get('forms', {}).get('count') == 12 and rk['qianjisan']['forms'].get('switch_cooldown_ms') == 0
    and rk['master_sword'].get('durability', {}).get('broken_cooldown_s') == 600 and rk['master_sword']['durability'].get('bonus_fuse') == 25,
    '第5轮：斗罗魂环9/只狼义手3件+不死斩/Fate乖离剑EX对界/千机伞12形态/大师之剑耐久40+25沉睡600s')
# W18 素材齐套（v6 新增）：19 件全部 sprite_ready，文件存在、RGBA 1536x1536、角 alpha=0、透明像素占比 50%-95%
SD = r'F:\Daodao\武器系统\素材'
sp_ok = []; sp_bad = []
for w in wl:
    fp = os.path.join(SD, w.get('sprite') or '')
    ok = bool(w.get('sprite_ready')) and bool(w.get('sprite')) and os.path.exists(fp)
    if ok:
        im = Image.open(fp)
        if im.mode != 'RGBA' or im.size != (1536, 1536):
            ok = False
        else:
            a = im.getchannel('A'); h = im.histogram()[0:10]
            tp = sum(h) / float(1536 * 1536)
            ok = (a.getpixel((0, 0)) == 0 and 0.50 <= tp <= 0.95)
    (sp_ok if ok else sp_bad).append(w['id'])
rec('W18', len(sp_ok) == 19 and not sp_bad, '素材齐套 %d/19 RGBA1536角透明真透明%s' % (len(sp_ok), ('' if not sp_bad else ' 缺:' + ','.join(sp_bad))))
# W19 精简（v8 新增）：武器项内空值 0 个（null/""/[]/{} 一律省略），文件体积 <= 38KB
_emp = 0
for w in wl:
    for v in w.values():
        if v in (None, '', [], {}): _emp += 1
_fsz = os.path.getsize(P)
rec('W19', _emp == 0 and _fsz <= 38 * 1024, '精简：空值 %d 个，体积 %d B ≤ 38912 B' % (_emp, _fsz))
print('WEAPON|n=%d|pass=%d|fail=%d|%s' % (len(res), sum(res), len(res) - sum(res), 'PASS' if all(res) else 'FAIL'))
sys.exit(0 if all(res) else 1)
