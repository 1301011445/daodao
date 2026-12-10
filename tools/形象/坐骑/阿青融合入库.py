# -*- coding: utf-8 -*-
"""阿青（species 10）五坐骑融合图入库（2026-12-10）
流程：_raw 原图 → 去白底 → 抠 bbox → 缩到最长边 1024 → 写进
      src\\_apk\\assets\\ridef{k}10.png（手机/资源包）与 src\\桌面分身\\_bundle\\（桌面 exe）
k: c 祥云 / h 木马 / s 飞剑 / d 小鹿 / p 纸鹤
"""
import os
from PIL import Image
import numpy as np

RAW = r'F:\Daodao\tools\形象\坐骑\_raw'
OUT_A = r'F:\Daodao\src\_apk\assets'
OUT_B = r'F:\Daodao\src\桌面分身\_bundle'
KEYS = [('c', '祥云'), ('h', '木马'), ('s', '飞剑'), ('d', '小鹿'), ('p', '纸鹤')]


def white_off(im):
    a = np.array(im.convert('RGBA')).astype(np.int16)
    al = a[..., 3]
    rgb = a[..., :3]
    white = (rgb[..., 0] > 238) & (rgb[..., 1] > 238) & (rgb[..., 2] > 238)
    edge = np.zeros(al.shape, bool)
    ew, eh = max(1, int(a.shape[1] * 0.05)), max(1, int(a.shape[0] * 0.05))
    edge[:, :ew] = True; edge[:, -ew:] = True
    edge[:eh, :] = True; edge[-eh:, :] = True
    kill = (al > 0) & ((white & edge) | (white & (al < 205)))
    rgb[kill] = 0
    al[kill] = 0
    al[al < 12] = 0
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al]).astype(np.uint8), 'RGBA')


def bbox(im):
    al = np.array(im)[..., 3] > 40
    ys, xs = np.where(al)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def process(src, dst):
    im = white_off(Image.open(src))
    im = im.crop(bbox(im))
    s = 1024 / max(im.size)
    im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    im = white_off(im)
    a = np.array(im)
    a[..., :3][a[..., 3] < 40] = 0
    im = Image.fromarray(a, 'RGBA')
    im.save(dst)
    wc = int(((a[..., 3] < 40) & (a[..., 0] > 243) & (a[..., 1] > 243) & (a[..., 2] > 243)).sum())
    return im.size, os.path.getsize(dst), wc


for k, nm in KEYS:
    src = os.path.join(RAW, 'ridef%s10_raw.png' % k)
    if not os.path.exists(src):
        print('缺', src); continue
    for outdir in (OUT_A, OUT_B):
        os.makedirs(outdir, exist_ok=True)
        dst = os.path.join(outdir, 'ridef%s10.png' % k)
        sz, by, wc = process(src, dst)
        print('%-4s %-4s -> %s %s %dB 透明白=%d' % (k, nm, os.path.basename(dst), sz, by, wc))

# 对照图（深底，五联）
ims = [Image.open(os.path.join(OUT_A, 'ridef%s10.png' % k)).convert('RGBA') for k, _ in KEYS]
h = 320
res = [im.resize((int(im.width * h / im.height), h), Image.LANCZOS) for im in ims]
W = sum(r.width for r in res) + 8 * (len(res) + 1)
sheet = Image.new('RGB', (W, h + 26), (32, 34, 38))
x = 8
for k, r in zip(KEYS, res):
    sheet.paste(r, (x, 22), r)
    from PIL import ImageDraw
    ImageDraw.Draw(sheet).text((x + 4, 4), dict(KEYS)[k], fill=(255, 230, 120))
    x += r.width + 8
sheet.save(r'F:\Daodao\_ridef10_sheet.png')
print('对照图 F:\\Daodao\\_ridef10_sheet.png')
