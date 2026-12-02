# -*- coding: utf-8 -*-
# 程序版本：v0.2 | 2026-12-02 | 立绘去白边：把轮廓上那圈亮白像素改成往里取色
r"""为什么之前那版没修好：我按「半透明像素混了白背景」去反混合，可实测那圈白边
alpha 基本已经到 250+，是立绘本身画死了一圈亮边（AI 出图抠白底常见）。手机端把
177x533 放大到 ~700px 高，这圈 1px 亮边被摊成 6–8px 的锯齿白带，就是用户截图的样子。

这一版改口径：
  1) 找边界带：透明区向外膨胀 4px 得到「轮廓外侧」，再与不透明区求交。
  2) 亮白判定：三通道最小值 >=185 且最大-最小 <=40（亮度高、饱和度低）。
  3) 边界带里的亮白像素，颜色改成从内侧取：反复用 3x3 已知像素均值向内填，
     填的是「内侧真实颜色」（黑发/皮肤/衣服色），alpha 不动。
  4) alpha<105 的碎点直接清掉（这类是抠图刷子留下的雾），不伤主体。

用法：E:\Python313\python.exe -X utf8 形象去白边.py [--apply]
"""
import glob, os, shutil, sys
import numpy as np
from PIL import Image

BUN = r"F:\Daodao\src\桌面分身\_bundle"
APK = r"F:\Daodao\src\_apk\assets"
BAK = r"F:\Daodao\_bak\defringe_20261202"
SPRITE_PAT = ("stand_", "walk8_", "wave_", "ride_", "expr_", "_walk6_", "peek", "mount_")


def dilate(m, k):
    """方形结构元膨胀，k 为半径（用切片累加，不依赖 scipy）。"""
    out = m.copy()
    for dy in range(-k, k + 1):
        for dx in range(-k, k + 1):
            if dy == 0 and dx == 0:
                continue
            sh = np.zeros_like(m)
            ys0, ys1 = max(0, dy), m.shape[0] + min(0, dy)
            xs0, xs1 = max(0, dx), m.shape[1] + min(0, dx)
            sh[ys0:ys1, xs0:xs1] = m[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
            out |= sh
    return out


def clean(path):
    a = np.asarray(Image.open(path).convert("RGBA")).astype(np.float32)
    rgb = a[:, :, :3]
    al = a[:, :, 3]
    outside = al < 40
    # 1) 轮廓外侧带
    ring = dilate(outside, 4) & ~outside
    # 2) 亮白且低饱和
    lo = rgb.min(axis=2)
    hi = rgb.max(axis=2)
    bright = (lo >= 175) & ((hi - lo) <= 46)
    target = ring & bright
    # 3) 从内侧取色：已知区 = 不透明且不是亮白
    known = (al >= 250) & ~bright
    fill = rgb.copy()
    cv = ~known & target
    for _ in range(8):
        if not cv.any():
            break
        acc = np.zeros_like(rgb)
        cnt = np.zeros(rgb.shape[:2], dtype=np.float32)
        ky = known | ~cv  # 可作为源的像素
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy == 0 and dx == 0:
                    continue
                sy0, sy1 = max(0, dy), rgb.shape[0] + min(0, dy)
                sx0, sx1 = max(0, dx), rgb.shape[1] + min(0, dx)
                s = ky[sy0 - dy:sy1 - dy, sx0 - dx:sx1 - dx]
                acc[sy0:sy1, sx0:sx1] += fill[sy0 - dy:sy1 - dy, sx0 - dx:sx1 - dx] * s[..., None]
                cnt[sy0:sy1, sx0:sx1] += s
        ok = cv & (cnt > 0)
        fill[ok] = acc[ok] / cnt[ok][:, None]
        known = known | ok
        cv = cv & ~ok
    a[:, :, :3] = fill
    # 4) 抠图雾点
    a[al < 105, 3] = 0.0
    # 5) 只做羽化，不做整圈腐蚀。
    #    2026-12-02 20:40 实测：整圈 MinFilter(3) 把 177px 立绘缩掉 1px 后，形象评审 A1 的头身比
    #    从 14/14 掉到 9/14（face_9 头高 65→45，颈部最窄点被削平，量不准），属于改了素材还改坏判据。
    #    只羽化不缩边，A1 与 A6 都能保住。
    im0 = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), mode="RGBA")
    from PIL import ImageFilter
    al2 = im0.split()[3].point(lambda v: 0 if v < 90 else v)
    al2 = al2.filter(ImageFilter.GaussianBlur(0.9))
    # 羽化会把 alpha 往外渗 1px，A6「四边留白 ≥1px」就会报触边（实测 face_0/face_2 中标），
    # 所以羽化后把最外圈 1px 直接清空。
    arr = np.asarray(al2).copy()
    arr[0, :] = 0
    arr[-1, :] = 0
    arr[:, 0] = 0
    arr[:, -1] = 0
    al2 = Image.fromarray(arr, "L")
    im0.putalpha(al2)
    return im0


def rim_score(im):
    """边界带上「亮白」像素占比，越低越干净。"""
    a = np.asarray(im).astype(np.int16)
    rgb = a[:, :, :3]
    al = a[:, :, 3]
    outside = al < 40
    ring = dilate(outside, 3) & ~outside
    if ring.sum() == 0:
        return 0.0
    lo = rgb.min(axis=2)
    hi = rgb.max(axis=2)
    return float(((ring & (lo >= 175) & ((hi - lo) <= 46)).sum()) / ring.sum())


def targets():
    for p in sorted(glob.glob(os.path.join(BUN, "face_*.png"))):
        yield p
    for p in sorted(glob.glob(os.path.join(APK, "*.png"))):
        if os.path.basename(p).startswith(SPRITE_PAT):
            yield p


def main():
    apply = "--apply" in sys.argv
    if apply:
        os.makedirs(BAK, exist_ok=True)
    rows = []
    for p in targets():
        b = rim_score(Image.open(p).convert("RGBA"))
        im2 = clean(p)
        af = rim_score(im2)
        rows.append((os.path.basename(p), b, af))
        if apply:
            shutil.copy2(p, os.path.join(BAK, os.path.basename(p)))
            im2.save(p)
    for nm, b, af in rows:
        print("  %-22s 亮白边 %5.1f%% → %5.1f%%" % (nm, b * 100, af * 100))
    worst = max(r[2] for r in rows)
    print("DEFRINGE2|n=%d|worst=%.1f%%|%s" % (len(rows), worst * 100, "APPLIED" if apply else "DRYRUN"))


if __name__ == "__main__":
    main()
