# -*- coding: utf-8 -*-
# 程序版本：v0.1 | 2026-12-03 | 轮廓毛刺判据：数「被一次开运算削掉的 1px 尖刺」占轮廓长度的比例
r"""为什么换口径：
  白边判据量的是「轮廓色 vs 内侧色」的跳变中位数 M。它测的其实是"有没有描边"，
  而手办质感的美术描边本来就是 1–2px 深色线，黑发、黑鞋紧贴透明区更是必然跳变——
  face_1(M=63)、mount_cloud(M=59) 这些高值多半是正常线稿，不是缺陷。继续调 M 阈值永远调不准。

  用户真正看见的毛病是「锯齿 / 毛刺」：轮廓上冒出的孤立 1px 尖。这在形态学上很好量：
  对 alpha>=128 的掩码先做 3x3 腐蚀再膨胀（开运算），干净的粗轮廓几乎不变，
  而锯齿尖会被削掉。P = 被削像素 / 轮廓长度。黑发黑鞋是大块实心，开运算动不了；
  白裙白靴也不会因为"白"而超标。这个口径对材质和配色都无感，只对毛刺敏感。
"""
import glob, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion, binary_dilation

BUN = r"F:\Daodao\src\桌面分身\_bundle"
APK = r"F:\Daodao\src\_apk\assets"
BAK = r"F:\Daodao\_bak\edgefix_20261203"
ST = np.ones((3, 3), bool)
SPRITE_PAT = ("face_", "stand_", "walk8_", "wave_", "ride_", "expr_",
              "mount_", "ball", "scene_", "peek_", "_walk")


def spike_ratio(p):
    a = np.asarray(Image.open(p).convert("RGBA"))
    m = a[:, :, 3] >= 128
    if m.sum() < 400:
        return None
    er = binary_erosion(m, ST)
    edge = m & ~er
    op = binary_dilation(er, ST)          # 开运算 = 先腐蚀再膨胀
    spike = m & ~op                       # 被削掉的尖
    blen = int(edge.sum())
    if blen < 100:
        return None
    return float(spike.sum()) / blen


def targets():
    out = []
    out += [q for q in glob.glob(os.path.join(BUN, "*.png"))
            if os.path.basename(q).startswith(SPRITE_PAT)]
    out += [q for q in glob.glob(os.path.join(APK, "*.png"))
            if os.path.basename(q).startswith(SPRITE_PAT)]
    return sorted(out)


def main():
    rows, pairs = [], []
    for p in targets():
        nm = os.path.basename(p)
        r = spike_ratio(p)
        if r is None:
            continue
        rows.append((r, nm, p))
        b = os.path.join(BAK, nm)
        if os.path.exists(b):
            r0 = spike_ratio(b)
            if r0 is not None:
                pairs.append((nm, r0, r))
    rows.sort(reverse=True)
    if pairs:
        d = [r0 - r for _, r0, r in pairs]
        print("BEFORE/AFTER n=%d  mean %.4f -> %.4f  降 %.4f  改善张数 %d/%d" % (
            len(pairs), np.mean([x[1] for x in pairs]), np.mean([x[2] for x in pairs]),
            np.mean(d), sum(1 for x in d if x > 0.002), len(d)))
        print("  变差最多的 5 张：")
        for nm, r0, r in sorted(pairs, key=lambda t: t[1] - t[2])[:5]:
            print("   %-20s %.4f -> %.4f (%+.1f%%)" % (nm, r0, r, (r - r0) * 100))
    ps = np.array([r for r, _, _ in rows])
    print("N=%d  P50=%.4f  P90=%.4f  P99=%.4f  max=%.4f (%s)" % (
        len(ps), np.percentile(ps, 50), np.percentile(ps, 90),
        np.percentile(ps, 99), ps.max(), rows[0][1]))
    print("最毛的 12 张：")
    for r, nm, _ in rows[:12]:
        print("   %-20s %.4f" % (nm, r))
    print("SPIKE|n=%d|p50=%.4f|p90=%.4f|p99=%.4f" % (
        len(ps), np.percentile(ps, 50), np.percentile(ps, 90), np.percentile(ps, 99)))


if __name__ == "__main__":
    main()
