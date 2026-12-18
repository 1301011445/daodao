# -*- coding: utf-8 -*-
"""口型层判据：14 个形象在桌面端/手机端都有对着当前立绘量出的嘴位，且落在实体像素上。"""
import base64, hashlib, io, os, re, sys
from PIL import Image, ImageDraw

ROOT = r'F:\Daodao'
PET = os.path.join(ROOT, 'src', '桌面分身', 'pet.cs')
BUNDLE = os.path.join(ROOT, 'src', '桌面分身', '_bundle')
MOBILE = [os.path.join(ROOT, '道-随身版.html'), os.path.join(ROOT, 'src', '_apk', 'assets', 'dao.html')]

def nums(pattern, text):
    m = re.search(pattern, text)
    if not m:
        return []
    return [float(x) for x in re.findall(r'-?\d+(?:\.\d+)?', m.group(1))]

def mobile_faces(path):
    s = open(path, encoding='utf-8').read()
    m = re.search(r'var FACES = \[(.*?)\];', s, re.S)
    if not m:
        return [], s
    return [Image.open(io.BytesIO(base64.b64decode(x))).convert('RGBA')
            for x in re.findall(r'data:image/[^;]+;base64,([^"\']+)', m.group(1))], s

checks = []
def add(name, ok, detail):
    checks.append((name, ok, detail))
    print(('PASS' if ok else 'FAIL'), name, detail)

pet = open(PET, encoding='utf-8').read()
dx = nums(r'float\[\] speakMouthX\s*=\s*\{([^}]+)\}', pet)
dy = nums(r'float\[\] speakMouthDY\s*=\s*\{([^}]+)\}', pet)
dw = nums(r'float\[\] speakMouthW\s*=\s*\{([^}]+)\}', pet)

# C1 桌面阵列完整、值在合理范围
ok_range = True
for arr in (dx, dy, dw):
    ok_range &= all(0.0 < v < 1.0 for v in arr)
add('C1_桌面阵列完整', len(dx) == 14 and len(dy) == 14 and len(dw) == 14 and ok_range,
    f'x={len(dx)} y={len(dy)} w={len(dw)}')

# C2 桌面口型块按脸文件号 fidx 取，并真正绘制
mouth_block = pet[pet.find('// 口型：嘴心按量出来的比例落到当前显示尺寸上'):]
mouth_block = mouth_block[:mouth_block.find('// 武器持握')] if '// 武器持握' in mouth_block else mouth_block
ok_fidx = ('speaking && fidx >= 0 && fidx < speakMouthDY.Length' in mouth_block
           and 'speakMouthDY[fidx]' in mouth_block and 'speakMouthX[fidx]' in mouth_block
           and 'speakMouthW[fidx]' in mouth_block and 'DrawMouthLayer(' in mouth_block)
add('C2_桌面按fidx取用', ok_fidx, f'uses_fidx={ok_fidx}')

# C3 手机端两页数组完整且完全一致
mobile_data = []
ok_m = True
for p in MOBILE:
    imgs, s = mobile_faces(p)
    mx = nums(r'var MOUTH_X\s*=\s*\[([^\]]+)\]', s)
    my = nums(r'var MOUTH_Y\s*=\s*\[([^\]]+)\]', s)
    mw = nums(r'var MOUTH_W\s*=\s*\[([^\]]+)\]', s)
    ok_m &= (len(imgs) == 14 and len(mx) == 14 and len(my) == 14 and len(mw) == 14
             and all(0.0 < v < 1.0 for v in mx + my + mw)
             and 'species < MOUTH_X.length' in s and 'MOUTH_X[species]' in s and 'MOUTH_Y[species]' in s and 'MOUTH_W[species]' in s)
    mobile_data.append((p, imgs, mx, my, mw))
same_arrays = mobile_data[0][2:] == mobile_data[1][2:]
sha = [hashlib.sha256(open(p, 'rb').read()).hexdigest()[:12] for p in MOBILE]
add('C3_手机两页一致', ok_m and same_arrays and sha[0] == sha[1],
    f'images={len(mobile_data[0][1])}/{len(mobile_data[1][1])} same_arrays={same_arrays} sha={sha}')

# C4 嘴心落在实体像素（±2px 邻域 alpha>=128）
bad_alpha = []
for i in range(14):
    im = Image.open(os.path.join(BUNDLE, f'face_{i}.png')).convert('RGBA'); W, H = im.size
    x, y = int(round(dx[i] * W)), int(round(dy[i] * H))
    mx = max(im.getpixel((min(W-1, max(0, x+a)), min(H-1, max(0, y+b))))[3]
             for a in range(-2, 3) for b in range(-2, 3))
    if mx < 128:
        bad_alpha.append(f'desk{i}@{x},{y}:a={mx}')
for tag, (_, imgs, mx, my, mw) in zip(('随身', '内置'), mobile_data):
    for i, im in enumerate(imgs):
        W, H = im.size
        x, y = int(round(mx[i] * W)), int(round(my[i] * H))
        a = max(im.getpixel((min(W-1, max(0, x+u)), min(H-1, max(0, y+v))))[3]
                for u in range(-2, 3) for v in range(-2, 3))
        if a < 128:
            bad_alpha.append(f'{tag}{i}@{x},{y}:a={a}')
add('C4_嘴心实体像素', len(bad_alpha) == 0, f'bad={bad_alpha}')

# C5 嘴心在头脸合理区域（避免量到胸口/画布边缘）
bad_pos = []
for i in range(14):
    if not (0.25 <= dx[i] <= 0.65 and 0.08 <= dy[i] <= 0.32):
        bad_pos.append(f'desk{i}:({dx[i]:.3f},{dy[i]:.3f})')
for _, _, mx, my, _ in mobile_data[:1]:
    for i in range(14):
        if not (0.25 <= mx[i] <= 0.65 and 0.08 <= my[i] <= 0.32):
            bad_pos.append(f'mob{i}:({mx[i]:.3f},{my[i]:.3f})')
add('C5_嘴心在头脸区', len(bad_pos) == 0, f'bad={bad_pos}')

# C6 嘴宽相对头脸不过大过小（太宽会盖住鼻子，太小于 1px 看不见）
bad_w = []
for i in range(14):
    if not (0.012 <= dw[i] <= 0.10):
        bad_w.append(f'desk{i}:{dw[i]:.4f}')
for _, _, _, _, mw in mobile_data[:1]:
    for i in range(14):
        if not (0.012 <= mw[i] <= 0.10):
            bad_w.append(f'mob{i}:{mw[i]:.4f}')
add('C6_嘴宽合理', len(bad_w) == 0, f'bad={bad_w}')

# C7 与“旧 sp10 单点版”不同：旧坐标 (0.4713, 0.1406) 在当前 10 号立绘上偏眼鼻，不再是它
old_ok = not (abs(dx[10] - 0.4713) < 0.01 and abs(dy[10] - 0.1406) < 0.01)
new_mobile_ok = max(abs(mobile_data[0][2][10] - 0.4713), abs(mobile_data[0][3][10] - 0.1406)) > 0.005
add('C7_10号嘴位已重测', old_ok and new_mobile_ok,
    f'desk10=({dx[10]:.4f},{dy[10]:.4f}) mob10=({mobile_data[0][2][10]:.4f},{mobile_data[0][3][10]:.4f})')

# C8 张嘴高度按嘴宽（0.57 比例）而不是按 baseW 写死，避免窄嘴形象变竖长条
# 2026-12-18 第35类八轮：开合量已从 mouthLevel 直通改成平滑后的 mouthShow，两种写法都算过
ok_h_desk = ('float mwD = baseW * mtw * 1.15f;' in mouth_block and 'mwD * 0.57f' in mouth_block)
ok_h_mob = True
for p, _, _, _, _ in mobile_data:
    s = open(p, encoding='utf-8').read()
    ok_h_mob &= ('var mh0 = mw0 * 0.57 * (0.18 + 0.82 * (mouthLevel / 100));' in s
                 or 'var mh0 = mw0 * 0.57 * (0.18 + 0.82 * mouthShow);' in s)
add('C8_嘴高按嘴宽', ok_h_desk and ok_h_mob, f'desktop={ok_h_desk} mobile={ok_h_mob}')

fails = [n for n, ok, _ in checks if not ok]
print('SUMMARY', 'PASS' if not fails else 'FAIL', f'{len(checks)-len(fails)}/{len(checks)}')
sys.exit(1 if fails else 0)