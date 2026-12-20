# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-20 | 场景优化轮（场景轮）：副本场景「游戏内基准图」8 门判据
"""场景基准判据 —— 副本场景从「3:2 定色稿」升级成「16:9 游戏内基准图」时的可算验收。

八门：
S1 画幅 16:9      |w/h - 16/9| / (16/9) <= 1%
S2 分辨率         长边 >= 2048 且 短边 >= 1152（2K 档；4K 只记录不比）
S3 色盘 P7 色相覆盖  12 格里占 >=3% 的格数 >=4、最大单格 <=45%、圆周跨度 >=100°（同 色盘判据.py）
S4 色盘 P8 冷暖对峙  暖区（<60° 或 >=330°）与冷区（170°–270°）各 >=8%
S5 色盘 P9 彩度分层  S 的 p90-p10 >=0.25 且 S>=0.35 占 >=8%
S6 定色锚点一致（对 --base 原定色稿）色相直方图余弦 >=0.90，且暖区、冷区占比差各 <=8 个百分点
S7 主体居中       暖高亮（v>=0.82 & s>=0.45 & 暖色相）面积 0.3%–5%，质心 x∈[0.40,0.60]、y∈[0.30,0.80]
S8 近景地面带     底部 15% 行里 s>=0.35 & v>=0.60 的像素 >=1%（湿地倒影/高光），且该带平均明度 >=0.15

统计口径与 色盘判据.py 一致：长边缩到 1024、排除 S<0.12 的近灰像素算色相。
用法：python 场景基准判据.py <成品图> [--base <原定色稿>] [--json out.json]
末行：SCENEBASE|<文件名>|checks=8|pass=n|fail=n|PASS/FAIL|...
"""
import os, sys, json
import numpy as np
from PIL import Image

TH = dict(aspect_tol=0.01, long_min=2048, short_min=1152,
          cover=4, top=0.45, span=100.0, warm=0.08, cool=0.08, dsat=0.25, hi=0.08, valid_s=0.12,
          cos=0.90, dpp=0.08, glow_v=0.82, glow_s=0.45, glow_lo=0.003, glow_hi=0.05,
          cx=(0.40, 0.60), cy=(0.30, 0.80), bot_frac=0.15, bot_hi=0.01, bot_v=0.15)


def load(path, long_side=1024):
    im = Image.open(path).convert('RGB')
    if max(im.size) > long_side:
        r = long_side / max(im.size)
        im = im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)
    return np.asarray(im, dtype=np.float32) / 255.0


def hsv(rgb):
    mx = rgb.max(axis=2); mn = rgb.min(axis=2); d = mx - mn
    s = np.where(mx > 1e-6, d / np.maximum(mx, 1e-6), 0.0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    idx = np.zeros_like(mx); nz = d > 1e-6
    idx = np.where(nz & (mx == r), (g - b) / np.maximum(d, 1e-6) % 6, idx)
    idx = np.where(nz & (mx == g) & (mx != r), (b - r) / np.maximum(d, 1e-6) + 2, idx)
    idx = np.where(nz & (mx == b) & (mx != r) & (mx != g), (r - g) / np.maximum(d, 1e-6) + 4, idx)
    return (idx / 6.0) % 1.0, s, mx


def palette(rgb):
    h, s, v = hsv(rgb)
    valid = s >= TH['valid_s']
    hv = h[valid] * 360.0
    if hv.size == 0:
        return None
    bins = np.clip((hv // 30).astype(int), 0, 11)
    share = np.bincount(bins, minlength=12) / bins.size
    cover = int((share >= 0.03).sum())
    top = float(share.max())
    # 圆周跨度：从最大空档的起点到终点（环形连续覆盖弧长）
    pres = [i for i in range(12) if share[i] >= 0.03]
    gaps = [(pres[(i + 1) % len(pres)] - pres[i]) % 12 for i in range(len(pres))] if len(pres) > 1 else [12]
    span = 360.0 - max(gaps) * 30.0 if len(pres) > 1 else 0.0
    warm = float(((hv < 60) | (hv >= 330)).mean())
    cool = float(((hv >= 170) & (hv <= 270)).mean())
    sv = s[valid]
    p90, p10 = np.percentile(sv, 90), np.percentile(sv, 10)
    hi = float((s >= 0.35).mean())
    return dict(share=share.tolist(), cover=cover, top=top, span=float(span), warm=warm, cool=cool,
                dsat=float(p90 - p10), hi=hi)


def cos_hist(a, b):
    a = np.asarray(a); b = np.asarray(b)
    return float((a * b).sum() / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12))


def run(path, base=None):
    res = []
    im = Image.open(path); W, H = im.size
    rgb = load(path)
    pal = palette(rgb)
    h, s, v = hsv(rgb)
    Hh, Ww = s.shape
    # S1
    aspect = W / H; want = 16 / 9; err = abs(aspect - want) / want
    res.append(('S1 画幅16:9', err <= TH['aspect_tol'], '%dx%d 比例 %.3f 偏差 %.1f%%(<=1%%)' % (W, H, aspect, err * 100)))
    # S2
    res.append(('S2 分辨率2K档', min(W, H) >= TH['short_min'] and max(W, H) >= TH['long_min'],
                '%dx%d 长边>=%d 短边>=%d（4K 仅记录不比）' % (W, H, TH['long_min'], TH['short_min'])))
    # S3-S5
    if pal is None:
        for n in ('S3 色盘P7色相覆盖', 'S4 色盘P8冷暖对峙', 'S5 色盘P9彩度分层'):
            res.append((n, False, '整幅近灰，无可判彩色像素'))
    else:
        res.append(('S3 色盘P7色相覆盖', pal['cover'] >= TH['cover'] and pal['top'] <= TH['top'] and pal['span'] >= TH['span'],
                    '12格占%d格(>=4) 最大单格%.0f%%(<=45%%) 跨度%.0f°(>=100)' % (pal['cover'], pal['top'] * 100, pal['span'])))
        res.append(('S4 色盘P8冷暖对峙', pal['warm'] >= TH['warm'] and pal['cool'] >= TH['cool'],
                    '暖区%.0f%%(>=8%%) 冷区%.0f%%(>=8%%)' % (pal['warm'] * 100, pal['cool'] * 100)))
        res.append(('S5 色盘P9彩度分层', pal['dsat'] >= TH['dsat'] and pal['hi'] >= TH['hi'],
                    'S的p90-p10=%.2f(>=0.25) S>=0.35占%.0f%%(>=8%%)' % (pal['dsat'], pal['hi'] * 100)))
    # S6
    if base and os.path.exists(base):
        bp = palette(load(base))
        if pal is None or bp is None:
            res.append(('S6 定色锚点一致', False, '缺彩色像素'))
        else:
            c = cos_hist(pal['share'], bp['share']); dw = abs(pal['warm'] - bp['warm']) * 100; dc = abs(pal['cool'] - bp['cool']) * 100
            ok = c >= TH['cos'] and dw <= TH['dpp'] * 100 and dc <= TH['dpp'] * 100
            res.append(('S6 定色锚点一致', ok, '直方图cos=%.3f(>=0.90) 暖差%.1fpp 冷差%.1fpp(各<=8pp)' % (c, dw, dc)))
    else:
        res.append(('S6 定色锚点一致', False, '未给 --base 或 base 不存在，无法比对（不给免检）'))
    # S7
    hd = h * 360.0
    glow = (v >= TH['glow_v']) & (s >= TH['glow_s']) & ((hd < 55) | (hd >= 345))
    frac = float(glow.mean())
    if glow.any():
        ys, xs = np.nonzero(glow); cx = float(xs.mean() / Ww); cy = float(ys.mean() / Hh)
        ok = TH['glow_lo'] <= frac <= TH['glow_hi'] and TH['cx'][0] <= cx <= TH['cx'][1] and TH['cy'][0] <= cy <= TH['cy'][1]
        res.append(('S7 主体居中', ok, '暖高亮面积%.2f%%(0.3–5%%) 质心x=%.3f(0.40–0.60) y=%.3f(0.30–0.80)' % (frac * 100, cx, cy)))
    else:
        res.append(('S7 主体居中', False, '没有暖高亮像素（灯笼/灯火缺失）'))
    # S8
    b0 = int(Hh * (1 - TH['bot_frac']))
    hb = float(((s[b0:] >= 0.35) & (v[b0:] >= 0.60)).mean()); mb = float(v[b0:].mean())
    res.append(('S8 近景地面带', hb >= TH['bot_hi'] and mb >= TH['bot_v'],
                '底部%.0f%%行面积高饱和高光%.1f%%(>=1%%) 带内平均明度%.2f(>=0.15)' % (TH['bot_frac'] * 100, hb * 100, mb)))
    npass = sum(1 for r in res if r[1]); nfail = len(res) - npass
    summary = 'SCENEBASE|%s|checks=%d|pass=%d|fail=%d|%s|res=%dx%d|warm=%.2f|cool=%.2f|dsat=%.2f|glow=%.3f' % (
        os.path.basename(path), len(res), npass, nfail, 'PASS' if nfail == 0 else 'FAIL', W, H,
        pal['warm'] if pal else -1, pal['cool'] if pal else -1, pal['dsat'] if pal else -1, frac)
    return res, summary


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__); sys.exit(2)
    path = args[0]; base = None; jout = None
    i = 1
    while i < len(args):
        if args[i] == '--base': base = args[i + 1]; i += 2
        elif args[i] == '--json': jout = args[i + 1]; i += 2
        else: i += 1
    res, summary = run(path, base)
    print('  图：%s（%s）' % (os.path.basename(path), Image.open(path).size))
    for n, ok, msg in res:
        print('  %s %-16s %s' % ('PASS' if ok else 'FAIL', n, msg))
    print(summary)
    if jout:
        json.dump(dict(file=path, base=base, checks=[dict(name=n, pass_=bool(ok), detail=m) for n, ok, m in res],
                       summary=summary), open(jout, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    sys.exit(0 if summary.split('|')[5] == 'PASS' else 1)


if __name__ == '__main__':
    main()