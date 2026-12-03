# -*- coding: utf-8 -*-
# 程序版本：v0.1 | 2026-12-03 | 脚底白斑诊断：底部带里孤立的高亮块
r"""用户手机截图里点过名的毛病：脚下那圈白斑。
成因不是"白边"，而是出图时阴影/地面残留被抠成了实心近白块，贴在鞋底下方，
跟着人一起搬，看着像踩着一团云。

判法：
  · 只在底部 12% 的带里找（脚在哪儿就在哪儿）
  · 近白 = RGB 三通道都 >= 232 且 alpha >= 200（实心，不是软边）
  · 连通块 >= 40 px
  · 与「同列上方 40px、alpha>=200 的像素平均色」差 > 55 —— 排掉白鞋、白袜、白裙摆
"""
import glob, os
import numpy as np
from PIL import Image
from scipy.ndimage import label, find_objects

BUN = r"F:\Daodao\src\桌面分身\_bundle"
APK = r"F:\Daodao\src\_apk\assets"
SPRITE_PAT = ("face_", "stand_", "walk8_", "wave_", "ride_", "expr_",
              "mount_", "peek_", "_walk")


def scan(p):
    a = np.asarray(Image.open(p).convert("RGBA")).astype(np.float32)
    H, W = a.shape[:2]
    rgb, al = a[:, :, :3], a[:, :, 3]
    y0 = int(H * 0.88)
    band_white = (rgb.min(axis=2) >= 232) & (al >= 200)
    band_white[:y0] = False
    lab, n = label(band_white)
    hits = []
    for i, sl in enumerate(find_objects(lab), start=1):
        if sl is None:
            continue
        ys, xs = sl
        area = int((lab[sl] == i).sum())
        if area < 40:
            continue
        cx0, cx1 = xs.start, xs.stop
        ys0 = ys.start
        up = a[max(0, ys0 - 40):ys0, cx0:cx1]
        ua = up[:, :, 3] >= 200
        if ua.sum() < 30:
            continue
        upc = up[:, :, :3][ua].mean(axis=0)
        me = a[sl][lab[sl] == i][:, :3].mean(axis=0)
        d = float(np.abs(upc - me).mean())
        if d > 55:
            hits.append((area, int(ys0), d))
    return hits


def main():
    rows = []
    for root in (BUN, APK):
        for p in sorted(glob.glob(os.path.join(root, "*.png"))):
            nm = os.path.basename(p)
            if not nm.startswith(SPRITE_PAT):
                continue
            if nm.startswith(("mount_", "scene_", "ball")):
                continue
            h = scan(p)
            if h:
                area = max(x[0] for x in h)
                rows.append((area, nm, len(h)))
    rows.sort(reverse=True)
    print("脚底白斑候选 %d 张（area, 文件名, 块数）" % len(rows))
    for area, nm, k in rows[:14]:
        print("   %-20s area=%5d  块=%d" % (nm, area, k))
    print("FOOTSPOT|n=%d|max=%d" % (len(rows), rows[0][0] if rows else 0))


if __name__ == "__main__":
    main()
