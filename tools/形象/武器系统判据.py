# -*- coding: utf-8 -*-
"""武器系统第一轮 判据：武器表结构完整、文件名/尺寸一致、挂点在图内且留边、武器长度合理。"""
import os, io, json, sys
from PIL import Image
P = r'F:\Daodao\武器系统\武器表.json'
BD = r'F:\Daodao\src\桌面分身\_bundle'
d = json.load(io.open(P, encoding='utf-8'))
res = []
def rec(k, ok, msg):
    res.append(ok); print('%s|%s|%s' % (k, 'PASS' if ok else 'FAIL', msg))
rec('W1', d.get('schema') == 'dao.weapon.v1' and len(d.get('weapons', [])) >= 1 and len(d.get('characters', [])) == 14,
    'schema=%s weapons=%d characters=%d' % (d.get('schema'), len(d.get('weapons', [])), len(d.get('characters', []))))
wl = d.get('weapons', [])
rec('W2', len(set(w['id'] for w in wl)) == len(wl) and all(w.get('states') and w.get('layer') in ('front_hand', 'back_hand') for w in wl),
    '武器 id 唯一、states 非空、layer 合法：' + ','.join(w['id'] for w in wl))
ok3 = True; ok4 = True; ok5 = True; bad = []
hs = []
for c in d.get('characters', []):
    p = os.path.join(BD, c['img'])
    if not os.path.exists(p): ok4 = False; bad.append(c['img'] + ':missing'); continue
    im = Image.open(p); w, h = im.size; hs.append(h)
    if [w, h] != list(c.get('size', [])): ok4 = False; bad.append(c['img'] + ':size')
    ax, ay = c.get('hand_anchor', [-1, -1])
    if not (0.05 * w <= ax <= 0.95 * w and 0.05 * h <= ay <= 0.95 * h): ok3 = False; bad.append(c['img'] + ':anchor')
rec('W3', ok3, '14 角色握持锚点均在图片内且留边 5%%' if ok3 else '锚点越界: ' + ','.join(bad))
rec('W4', ok4, '14 张 face 文件存在且 size 与实测一致' if ok4 else '文件/尺寸异常: ' + ','.join(bad))
mh = min(hs) if hs else 0
ok5 = all(0 < w['len_px'] <= 0.6 * mh for w in wl)
rec('W5', ok5, '武器长度 max=%d ≤ 0.6×最矮角色(%d)=%d' % (max(w['len_px'] for w in wl), mh, int(0.6 * mh)))
unc = [c['id'] for c in d.get('characters', []) if not c.get('anchor_calibrated')]
rec('W6', len(unc) == 14 and '待标定' in d.get('note', ''), '全部 %d 角色锚点显式标记待标定，note 已写明' % len(unc))
print('WEAPON|n=%d|pass=%d|fail=%d|%s' % (len(res), sum(res), len(res) - sum(res), 'PASS' if all(res) else 'FAIL'))
sys.exit(0 if all(res) else 1)
