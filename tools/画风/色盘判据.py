# -*- coding: utf-8 -*-
"""色盘判据：一幅画到底"颜色够不够多样"，三条可算的判据（本地版，无外部依赖，只需 numpy/Pillow）。

P7 色相覆盖   12 格（每格 30°）：has>=3% 的格数 >= 4、最大单格 <= 45%、色相跨度 >= 100°
P8 冷暖对峙   暖区（h<60° 或 h>=330°）且 冷区（170°~270°）各占 >= 8%
P9 彩度分层   S 的 p90-p10 >= 0.25 且 S>=0.35 的像素占 >= 8%

统计口径是整幅画面（油画是画布），只排除 S<0.12 的近灰像素。
用法：
  python 色盘判据.py <图片> [更多图片...] [--json]
  python 色盘判据.py --dir <目录>
末行：PAL|<文件名>|checks=3|pass=n|fail=n|PASS/FAIL
"""
import os, sys, json, glob
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None

TH = dict(cover=4, top=0.45, span=100.0, warm=0.08, cool=0.08, dsat=0.25, hi=0.08, valid_s=0.12)


def load(path, long_side=1024):
    im = Image.open(path).convert('RGB')
    if max(im.size) > long_side:
        r = long_side / max(im.size)
        im = im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)
    return np.asarray(im, dtype=np.float32) / 255.0


def hsv(rgb):
    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    d = mx - mn
    s = np.where(mx > 1e-6, d / np.maximum(mx, 1e-6), 0.0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    h = np.zeros_like(mx)
    nz = d > 1e-6
    idx = np.where(nz & (mx == r), (g - b) / np.maximum(d, 1e-6) % 6, 0)
    idx = np.where(nz & (mx == g) & (mx != r), (b - r) / np.maximum(d, 1e-6) + 2, idx)
    idx = np.where(nz & (mx == b) & (mx != r) & (mx != g), (r - g) / np.maximum(d, 1e-6) + 4, idx)
    h = (idx / 6.0) % 1.0
    return h, s, mx


def checks(path):
    rgb = load(path)
    h, s, v = hsv(rgb)
    valid = s >= TH['valid_s']
    hv = h[valid] * 360.0
    if hv.size == 0:
        return None, [("P7 色相覆盖", False, "整幅近灰，没有可判的彩色像素"),
                      ("P8 冷暖对峙", False, "同上"),
                      ("P9 彩度分层", False, "同上")]
    bins = np.clip((hv // 30).astype(int), 0, 11)
    share = np.bincount(bins, minlength=12) / bins.size
    cover = int((share >= 0.03).sum())
    top = float(share.max())
    span = 0.0
    if cover >= 2:
        occ = np.where(share >= 0.03)[0]
        # 圆周上最大连续空档：把 12 格首尾接起来算
        ext = np.concatenate([occ, occ + 12])
        gap = int(np.max(np.diff(ext))) - 1
        span = float(360 - gap * 30)
    warm = float(((hv < 60) | (hv >= 330)).mean())
    cool = float(((hv >= 170) & (hv <= 270)).mean())
    sv = s[valid]
    p10, p90 = np.percentile(sv, [10, 90])
    hi = float((sv >= 0.35).mean())
    res = [
        ("P7 色相覆盖", cover >= TH['cover'] and top <= TH['top'] and span >= TH['span'],
         "12 格占 %d 格(≥%d) 最大单格 %.0f%%(≤%.0f%%) 跨度 %.0f°(≥%.0f) 分布 %s"
         % (cover, TH['cover'], top * 100, TH['top'] * 100, span, TH['span'],
            ','.join('%.0f' % (x * 100) for x in share))),
        ("P8 冷暖对峙", warm >= TH['warm'] and cool >= TH['cool'],
         "暖区 %.0f%%(≥%.0f%%) 冷区 %.0f%%(≥%.0f%%)" % (warm * 100, TH['warm'] * 100, cool * 100, TH['cool'] * 100)),
        ("P9 彩度分层", (p90 - p10) >= TH['dsat'] and hi >= TH['hi'],
         "S 的 p90-p10=%.2f(≥%.2f) S≥0.35 占 %.0f%%(≥%.0f%%)" % (p90 - p10, TH['dsat'], hi * 100, TH['hi'] * 100)),
    ]
    return dict(cover=cover, top=top, span=span, warm=warm, cool=cool, dsat=float(p90 - p10), hi=hi), res


def run_one(path, as_json=False):
    m, res = checks(path)
    ok = sum(1 for _, p, _ in res if p)
    badge = "PASS" if ok == len(res) else "FAIL"
    if not as_json:
        print("  图：%s（%dx%d）" % (os.path.basename(path), *Image.open(path).size))
        for name, p, detail in res:
            print("  %s %-12s %s" % ("PASS" if p else "FAIL", name, detail))
        print("PAL|%s|checks=%d|pass=%d|fail=%d|%s" % (os.path.basename(path), len(res), ok, len(res) - ok, badge))
    else:
        print(json.dumps(dict(file=os.path.basename(path), **{k: m[k] for k in m}), ensure_ascii=False))
    return ok == len(res)


def main(argv):
    args = [a for a in argv[1:] if not a.startswith('--')]
    as_json = '--json' in argv
    if '--dir' in argv:
        i = argv.index('--dir')
        d = argv[i + 1]
        args = sorted(glob.glob(os.path.join(d, '*.png')) + glob.glob(os.path.join(d, '*.jpg')))
    if not args:
        print(__doc__)
        return 2
    allok = True
    for p in args:
        allok &= run_one(p, as_json)
    return 0 if allok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
