# -*- coding: utf-8 -*-
"""阿青独角兽融合图换新版（2026-12-10）
旧 ridef_10.png 是并腿侧坐（两腿都在近侧、一脚踩镫），换成跨坐版（膝弯垂下、近侧腿分在马腹两侧的可见一侧）。
旧图先备份到 src\\_bak\\ridef_10_侧座_20261210.png。
"""
import os
import shutil
import urllib.request
from PIL import Image
import numpy as np

RAW = r'F:\Daodao\tools\形象\坐骑\_raw\ridef_10_raw_new.png'
NEW_URL = 'https://aka.doubaocdn.com/s/7AUFhuy1lO'
A = r'F:\Daodao\src\_apk\assets\ridef_10.png'
B = r'F:\Daodao\src\桌面分身\_bundle\ridef_10.png'
BAK = r'F:\Daodao\src\_bak\ridef_10_侧座_20261210.png'


def white_off(im):
    a = np.array(im.convert('RGBA')).astype(np.int16)
    al = a[..., 3]; rgb = a[..., :3]
    white = (rgb[..., 0] > 238) & (rgb[..., 1] > 238) & (rgb[..., 2] > 238)
    edge = np.zeros(al.shape, bool)
    ew, eh = max(1, int(a.shape[1] * 0.05)), max(1, int(a.shape[0] * 0.05))
    edge[:, :ew] = True; edge[:, -ew:] = True
    edge[:eh, :] = True; edge[-eh:, :] = True
    kill = (al > 0) & ((white & edge) | (white & (al < 205)))
    rgb[kill] = 0; al[kill] = 0; al[al < 12] = 0
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al]).astype(np.uint8), 'RGBA')


def bbox(im):
    al = np.array(im)[..., 3] > 40
    ys, xs = np.where(al)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


if not os.path.exists(RAW):
    urllib.request.urlretrieve(NEW_URL, RAW)
im = white_off(Image.open(RAW))
im = im.crop(bbox(im))
s = 1024 / max(im.size)
im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
im = white_off(im)
a = np.array(im); a[..., :3][a[..., 3] < 40] = 0
im = Image.fromarray(a, 'RGBA')

os.makedirs(os.path.dirname(BAK), exist_ok=True)
if os.path.exists(A) and not os.path.exists(BAK):
    shutil.copy2(A, BAK)
for p in (A, B):
    im.save(p)
print('新图', im.size, os.path.getsize(A), 'B')
print('备份', os.path.exists(BAK), BAK)

# 新旧对照
old = Image.open(BAK).convert('RGBA')
h = 420
r1 = old.resize((int(old.width * h / old.height), h), Image.LANCZOS)
r2 = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
sheet = Image.new('RGB', (r1.width + r2.width + 24, h + 26), (32, 34, 38))
sheet.paste(r1, (8, 22), r1)
sheet.paste(r2, (r1.width + 16, 22), r2)
from PIL import ImageDraw
d = ImageDraw.Draw(sheet)
d.text((10, 6), '旧：并腿侧坐', fill=(255, 140, 140))
d.text((r1.width + 18, 6), '新：跨坐（膝弯垂下）', fill=(140, 235, 160))
sheet.save(r'F:\Daodao\_ridef10_new_vs_old.png')
print('对照图 F:\\Daodao\\_ridef10_new_vs_old.png')
