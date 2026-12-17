# -*- coding: utf-8 -*-
import io, json, os, sys
P = r'F:\Daodao\武器系统\武器表.json'
d = json.load(io.open(P, encoding='utf-8'))
m = {'sword':'weapon_sword.png','brush':'weapon_brush.png','fan':'weapon_fan.png','ruler':'weapon_ruler.png'}
for w in d['weapons']:
    w['sprite'] = m.get(w['id'], '')
    w['sprite_ready'] = bool(m.get(w['id']))
d['note'] = d['note'].replace('尚未接 pet.cs', '首批 4 件素材已出（武器系统/素材/weapon_*.png 透明底 1536px）；锚点仍待标定，尚未接 pet.cs')
io.open(P,'w',encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
for p, line in [
 (r'F:\Daodao\待优化.txt', '[P2] 武器系统素材首批 4 件已出：武器系统/素材/weapon_sword|brush|fan|ruler.png（RGBA 透明底 1536px，已写 sprite 字段）；待出剩余 15 件（scissors/nail 与 7 忍刀等）、锚点标定、接 pet.cs。'),
 (r'F:\Daodao\学习台账.txt', '2026-12-17 主动认领：武器系统首批素材 4 件（长剑/毛笔/折扇/戒尺）透明底 PNG 落盘，武器表加 sprite/sprite_ready 字段；判据复跑 PASS；未发版。'),
]:
    io.open(p,'a',encoding='utf-8').write('\n'+line+'\n')
print('assets field added')
