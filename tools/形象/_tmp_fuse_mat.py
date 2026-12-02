# -*- coding: utf-8 -*-
"""下载大模型出的「人+坐骑」整图，白底抠成透明，存进桌面 _bundle 与手机 assets。"""
import io, os, urllib.request
import numpy as np
from PIL import Image

JOBS = [
    ('https://aka.doubaocdn.com/s/H06IKInS8R', 'ridefc8.png'),
    ('https://aka.doubaocdn.com/s/FWVVUEGXUF', 'ridefs8.png'),
    ('https://aka.doubaocdn.com/s/weGF4pjdlT', 'ridefp8.png'),
]
OUT_DIRS = [r'F:\Daodao\src\桌面分身\_bundle', r'F:\Daodao\src\_apk\assets']


def key_white(im, thr=214, soft=238):
    a = np.asarray(im.convert('RGBA')).astype(np.float32)
    rgb = a[..., :3]
    lum = rgb.min(axis=2)
    sat = rgb.max(axis=2) - lum
    whiteish = (lum >= thr) & (sat <= 16)
    reach = np.zeros_like(whiteish)
    reach[0, :] = whiteish[0, :]
    reach[-1, :] = whiteish[-1, :]
    reach[:, 0] = whiteish[:, 0]
    reach[:, -1] = whiteish[:, -1]
    for _ in range(3000):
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
    edge = (~reach) & (lum < soft)
    near = np.zeros_like(reach)
    near[1:, :] |= reach[:-1, :]
    near[:-1, :] |= reach[1:, :]
    near[:, 1:] |= reach[:, :-1]
    near[:, :-1] |= reach[:, 1:]
    feather = edge & near
    frac = ((soft - lum) / float(soft - thr)).clip(0, 1)
    alpha[feather] = 255 * np.where(lum[feather] > thr, frac[feather] * 0.5 + 0.5, 1)
    solid = alpha > 250
    body = rgb[solid].mean(axis=0) if solid.any() else np.array([140, 140, 140], np.float32)
    rgb2 = rgb.copy()
    pale = (alpha < 250) & (lum > 225)
    rgb2[pale] = body
    rgb2[alpha < 6] = body
    out = np.dstack([rgb2.clip(0, 255), alpha.clip(0, 255)]).astype(np.uint8)
    im2 = Image.fromarray(out, 'RGBA')
    bb = im2.split()[3].getbbox()
    return im2.crop(bb)


def grab(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    return Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=120).read()))


if __name__ == '__main__':
    for url, name in JOBS:
        im = key_white(grab(url))
        for d in OUT_DIRS:
            im.save(os.path.join(d, name), optimize=True)
        im.save(os.path.join(r'F:\Daodao\_bak', name), optimize=True)
        print(name, im.size)
