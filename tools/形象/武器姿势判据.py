# -*- coding: utf-8 -*-
"""武器姿势判据：握点在实体像素上、角色手位/素材/手机端一致、交叉双兵单剑化。"""
import os, re, sys
from PIL import Image
ROOT = r'F:\Daodao'
PET = os.path.join(ROOT, 'src', '桌面分身', 'pet.cs')
MAT = os.path.join(ROOT, '武器系统', '素材')
MOBILE = [os.path.join(ROOT, '道-随身版.html'), os.path.join(ROOT, 'src', '_apk', 'assets', 'dao.html')]

def nums(pattern, s):
    m = re.search(pattern, s)
    if not m: return []
    return [float(x) for x in re.findall(r'-?\d+(?:\.\d+)?', m.group(1))]

s = open(PET, encoding='utf-8').read()
names = re.findall(r'"([^|"]+)\|([a-z_]+)"', re.search(r'WPN_NAMES = \{(.*?)\};', s).group(1))
ids = [b for a, b in names]
GX = nums(r'WPN_GX = \{([^}]+)\}', s); GY = nums(r'WPN_GY = \{([^}]+)\}', s)
ROT = nums(r'WPN_ROT = \{([^}]+)\}', s)
AX = nums(r'WPN_AX = \{([^}]+)\}', s); AY = nums(r'WPN_AY = \{([^}]+)\}', s)
checks = []
def add(name, ok, detail):
    checks.append((name, ok, detail)); print(('PASS' if ok else 'FAIL'), name, detail)

# C1 数组长度与编号
ok = len(ids) == 19 and len(GX) == 19 and len(GY) == 19 and len(ROT) == 19 and len(AX) == 14 and len(AY) == 14
add('C1_数组完整', ok, f'weapons={len(ids)} gx={len(GX)} gy={len(GY)} rot={len(ROT)} ax={len(AX)} ay={len(AY)}')

# C2 素材存在 + 单剑化
files = []; missing = []; not_single = []
for wid in ids:
    fn = f'weapon_{wid}_single.png' if wid in ('hiramekarei', 'kiba') else f'weapon_{wid}.png'
    p = os.path.join(MAT, fn)
    if not os.path.exists(p): missing.append(fn)
    files.append(p)
    if wid in ('hiramekarei', 'kiba'):
        im = Image.open(p); ratio = im.height / max(1, im.width)
        if ratio < 3.0: not_single.append(f'{wid}:{ratio:.2f}')
add('C2_素材齐全', len(missing) == 0, f'found={19-len(missing)}/19 missing={missing}')
add('C3_双兵单剑化', len(not_single) == 0, f'single_ratio_fail={not_single}')

# C4 握点落在实体像素（±2px 邻域 max alpha >=128）
bad_grip = []
for i, p in enumerate(files):
    im = Image.open(p).convert('RGBA'); W, H = im.size
    x, y = int(GX[i] * W), int(GY[i] * H)
    mx = max(im.getpixel((min(W-1, max(0, x+dx)), min(H-1, max(0, y+dy))))[3] for dx in range(-2, 3) for dy in range(-2, 3))
    if mx < 128: bad_grip.append(f'{ids[i]}:({GX[i]:.3f},{GY[i]:.3f}) a={mx}')
add('C4_握点实心', len(bad_grip) == 0, f'bad={bad_grip}')

# C5 角色手位在身体合理范围
bad_anchor = []
for i, (x, y) in enumerate(zip(AX, AY)):
    if not (0.05 <= x <= 0.95 and 0.30 <= y <= 0.75): bad_anchor.append(f'sp{i}:({x:.2f},{y:.2f})')
add('C5_手位范围', len(bad_anchor) == 0, f'bad={bad_anchor}')

# C6 手机端两文件锚点与桌面一致
desk = [round(v, 4) for v in AX], [round(v, 4) for v in AY]
bad_mobile = []
for mp in MOBILE:
    h = open(mp, encoding='utf-8').read()
    ma = [round(float(x), 4) for x in re.search(r'var WPN_AX = \[([^\]]+)\]', h).group(1).split(',')]
    my = [round(float(x), 4) for x in re.search(r'var WPN_AY = \[([^\]]+)\]', h).group(1).split(',')]
    if ma != desk[0] or my != desk[1]: bad_mobile.append(os.path.basename(mp))
add('C6_手机锚点一致', len(bad_mobile) == 0, f'bad={bad_mobile}')

# C7 素材为透明底（四角 alpha=0）
bad_alpha = []
for i, p in enumerate(files):
    im = Image.open(p).convert('RGBA'); W, H = im.size
    corners = [im.getpixel((0,0))[3], im.getpixel((W-1,0))[3], im.getpixel((0,H-1))[3], im.getpixel((W-1,H-1))[3]]
    if max(corners) > 32: bad_alpha.append(ids[i])
add('C7_透明底', len(bad_alpha) == 0, f'bad={bad_alpha}')

fails = [n for n, ok, d in checks if not ok]
print('SUMMARY', 'PASS' if not fails else 'FAIL', f'{len(checks)-len(fails)}/{len(checks)}')
sys.exit(1 if fails else 0)