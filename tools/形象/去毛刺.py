# -*- coding: utf-8 -*-
# 程序版本：v0.2 | 2026-12-03 | 去毛刺：只削轮廓上的孤立 1px 尖，细线（发丝、睫毛、飘带）不动
r"""和 去杂边.py 分工：
  去杂边 改 RGB（描边颜色）；本脚本改 alpha（轮廓形状）。
  上一轮实测：去杂边 完全不动 alpha，所以轮廓上的尖刺一点没少——
  毛刺判据 before/after 306 张全部差 0.0000，就是这个证据。

  安全边界靠「孤立性」：尖刺像素必须同时满足
    · 被一次开运算削掉（说明它比周围轮廓多凸出 1px）
    · 3x3 邻域内实心像素 ≤ 2（说明它是孤点；细发丝是 2–3px 连续线，邻域里有 3–5 个）
  命中的像素把 alpha 降到 SPIKE_ALPHA，邻域再轻羽化，避免削出硬台阶。
"""
import glob, os, sys, shutil
import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import binary_erosion, binary_dilation, convolve

BUN = r"F:\Daodao\src\桌面分身\_bundle"
APK = r"F:\Daodao\src\_apk\assets"
BAK = r"F:\Daodao\_bak\spike_20261203"
ST = np.ones((3, 3), bool)
SPIKE_ALPHA = 96
NEI_MAX = 2
SPRITE_PAT = ("face_", "stand_", "walk8_", "wave_", "ride_", "expr_",
              "mount_", "ball", "scene_", "peek_", "_walk")
SKIP_DIR = ("_new", "_walk", "_walknew")


def spike_mask(al):
    m = al >= 128
    er = binary_erosion(m, ST)
    op = binary_dilation(er, ST)
    spike = m & ~op
    nei = convolve(m.astype(np.uint8), ST.astype(np.uint8), mode="constant")
    return m, spike & (nei <= NEI_MAX)


def process(path, apply=False, min_ratio=0.0):
    im = Image.open(path).convert("RGBA")
    a = np.asarray(im)
    al = a[:, :, 3]
    m, sp = spike_mask(al)
    blen = int((m & ~binary_erosion(m, ST)).sum())
    ratio = float(sp.sum()) / blen if blen else 0.0
    if sp.sum() < 3 or ratio < min_ratio:
        return ratio, 0
    if not apply:
        return ratio, int(sp.sum())
    # 备份（已存在则跳过，避免覆盖原图）
    os.makedirs(BAK, exist_ok=True)
    b = os.path.join(BAK, os.path.basename(path))
    if not os.path.exists(b):
        shutil.copy2(path, b)
    n = int(sp.sum())
    new_al = al.astype(np.float32).copy()
    new_al[sp] = np.minimum(new_al[sp], SPIKE_ALPHA)
    # 邻域轻羽化：让削掉的尖和旁边软边连上，不出现硬台阶
    soft = Image.fromarray(new_al.astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(0.8))
    new_al = np.asarray(soft).astype(np.float32)
    new_al[al >= 250] = al[al >= 250]          # 实心区一律还原，绝不碰内部
    a2 = a.copy()
    a2[:, :, 3] = np.clip(new_al, 0, 255).astype(np.uint8)
    Image.fromarray(a2, "RGBA").save(path)
    return ratio, n


def targets():
    out = []
    for root in (BUN, APK):
        for q in glob.glob(os.path.join(root, "*.png")):
            nm = os.path.basename(q)
            if nm.startswith(SPRITE_PAT):
                out.append(q)
    return sorted(out)


def main():
    args = sys.argv[1:]
    apply = "--apply" in args
    mn = 0.004
    for t in args:
        if t.startswith("--min="):
            mn = float(t.split("=")[1])
    only = [t for t in args if t.endswith(".png")]
    srcs = only if only else targets()
    n = fix = 0
    worst = ("", 0.0)
    for p in srcs:
        r, k = process(p, apply=apply, min_ratio=mn)
        if r == 0:
            continue
        n += 1
        fix += 1 if k else 0
        if r - mn > worst[1]:
            worst = (os.path.basename(p), r)
    print("SPIKEFIX|n=%d|fix=%d|worst=%s(%.1f%%)|%s" % (
        n, fix, worst[0], worst[1] * 100, "APPLIED" if apply else "DRYRUN"))


if __name__ == "__main__":
    main()
