# -*- coding: utf-8 -*-
"""白底 → 透明：从四边灌水，只抠与边界连通的近白像素，边缘按亮度给半透明，最后裁到 bbox。"""
import io, sys, urllib.request
import numpy as np
from PIL import Image

def key_white(src_img, thr=214, soft=238):
    a = np.asarray(src_img.convert('RGBA')).astype(np.float32)
    rgb = a[..., :3]
    lum = rgb.min(axis=2)
    sat = rgb.max(axis=2) - lum
    whiteish = (lum >= thr) & (sat <= 16)
    h, w = whiteish.shape
    reach = np.zeros_like(whiteish)
    reach[0, :] = whiteish[0, :]
    reach[-1, :] = whiteish[-1, :]
    reach[:, 0] = whiteish[:, 0]
    reach[:, -1] = whiteish[:, -1]
    for _ in range(4000):
        new = reach.copy()
        new[1:, :] |= reach[:-1, :]
        new[:-1, :] |= reach[1:, :]
        new[:, 1:] |= reach[:, :-1]
        new[:, :-1] |= reach[:, 1:]
        new &= whiteish
        if (new == reach).all():
            break
        reach = new
    alpha = np.where(reach, 0, 255).astype(np.float32)
    # 边缘羽化：紧邻挖空区、亮度在 thr..soft 之间的像素给半透明
    edge = (~reach) & (lum < soft)
    near = np.zeros_like(reach)
    near[1:, :] |= reach[:-1, :]
    near[:-1, :] |= reach[1:, :]
    near[:, 1:] |= reach[:, :-1]
    near[:, :-1] |= reach[:, 1:]
    feather = edge & near
    frac = ((soft - lum) / max(1.0, (float(soft) - float(thr)))).clip(0, 1)
    alpha[feather] = 255 * np.where(lum[feather] > thr, frac[feather] * 0.5 + 0.5, 1)
    # 半透明处去白：把近白 RGB 压到主体色
    solid = alpha > 250
    body = rgb[solid].mean(axis=0) if solid.any() else np.array([140, 140, 140], np.float32)
    rgb2 = rgb.copy()
    pale = (alpha < 250) & (lum > 225)
    rgb2[pale] = body
    rgb2[alpha < 6] = body
    out = np.dstack([rgb2.clip(0, 255), alpha.clip(0, 255)]).astype(np.uint8)
    im = Image.fromarray(out, 'RGBA')
    bb = im.split()[3].getbbox()
    return im.crop(bb)

def grab(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    return Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=120).read()))

if __name__ == '__main__':
    jobs = [
        ('https://aka.doubaocdn.com/s/rUtUc9ZIzF', 'ridefh8.png'),
        ('https://aka.doubaocdn.com/s/QGkHKJyArf', 'ridefd8.png'),
    ]
    for url, name in jobs:
        im = key_white(grab(url))
        im.save('/home/user/道/_bak/' + name)
        print(name, im.size)
