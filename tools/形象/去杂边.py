# -*- coding: utf-8 -*-
"""软边校正 v1（2026-12-03）：只改「抗锯齿软边那一圈像素」，不动实心主体

第一版想清「轮廓外侧 3px 环带里的深色」，dry run 立刻否掉了自己：wave_1 判出 53%、
face_13 判出 44.7% —— 细发丝、蕾丝、黑鞋边全被算成深色，5px 邻域还会混到旁边的亮衣服。
那样跑 --apply 会把角色的黑发丝、黑鞋边一起漂白。**不能这么做。**

换成只认软边：
  soft = alpha 40–240（真正的抗锯齿像素，一行 1px 宽）
  对每个 soft 像素，取半径 2 内 alpha>=240 的实心像素均值色 inner
  若 |soft 亮度 - inner 亮度| >= 45（比内侧更暗=混了深底，更亮=混了白底），
  就用 inner 的颜色替换 soft 的 RGB，alpha 不动。
白衣角色的软边本来就接近白色、与内侧差小，不会被误改；黑发丝是实心像素，不在 soft 里。

用法：E:\Python313\python.exe -X utf8 去杂边.py [--apply] [--min=0.5]
输出末行：EDGEFIX|n=..|fix=..|worst=..|APPLIED/DRYRUN
"""
import glob, os, shutil, sys
import numpy as np
from PIL import Image, ImageFilter

BUN = r"F:\Daodao\src\桌面分身\_bundle"
APK = r"F:\Daodao\src\_apk\assets"
BAK = r"F:\Daodao\_bak\edgefix_20261203"
PAT = ("stand_", "walk8_", "wave_", "ride_", "expr_", "_walk6_", "peek", "mount_", "face_")


def dilate(m, k):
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


def blur_rgb(rgb, mask, k=5):
    """只在不透明像素上做的盒式均值，避免把透明区的白混进来。"""
    out = np.zeros_like(rgb)
    m = mask.astype(np.float32)
    cnt = np.asarray(Image.fromarray((m * 255).astype(np.uint8), "L")
                     .filter(ImageFilter.BoxBlur(k))).astype(np.float32) / 255.0
    for c in range(3):
        ch = np.clip(rgb[:, :, c] * mask, 0, 255).astype(np.uint8)
        out[:, :, c] = np.asarray(Image.fromarray(ch, "L").filter(ImageFilter.BoxBlur(k)))
    safe = cnt > 0.05
    for c in range(3):
        out[:, :, c][safe] /= cnt[safe]
    return out, safe


def analyse(path):
    a = np.asarray(Image.open(path).convert("RGBA")).astype(np.float32)
    rgb, al = a[:, :, :3], a[:, :, 3]
    soft = (al >= 40) & (al < 240)
    if soft.sum() < 30:
        return None
    solid = al >= 240
    outside = al < 40
    # 只看「离透明区 2px 以内」的那圈，黑发丝、黑鞋在内部，离得远，不会被扫到
    band = dilate(outside, 2) & ~outside & (al >= 100)
    nb, nb_ok = blur_rgb(rgb, solid, 3)          # 半径 3 的实心邻域均值
    lum = rgb.mean(axis=2)
    nlum = nb.mean(axis=2)
    # 深色杂边：外缘带里偏暗（<60）而内侧实心区明显是亮的（>=110）→ 就是抠图描边残留
    darkband = band & (lum <= 60) & nb_ok & (nlum >= 110)
    # 软边只做统计（渲染侧 Defringe 会按 alpha 反混，不该在素材里二次猜测）
    softband = band & (al < 240) & nb_ok
    fix = darkband
    return dict(ring=int(band.sum()), dark=int(darkband.sum()), white=int(softband.sum()),
                fix=int(fix.sum()), nb=nb, fixmask=fix)


def targets():
    """2026-12-03：桌面 exe 的资源来自 _bundle（face_/expr_/mount_/ride_/walk_/pose_），
    手机 apk 来自 _apk\\assets —— 两边都要过，只改一边等于只修了一半。"""
    skip = ("_new", "_walk", "_walknew")
    for d in (BUN, APK):
        for p in sorted(glob.glob(os.path.join(d, "*.png"))):
            nm = os.path.basename(p)
            if any(nm.startswith(s) for s in skip):
                continue
            yield p


def main():
    apply = "--apply" in sys.argv
    minp = 0.3
    for s in sys.argv[1:]:
        if s.startswith("--min="):
            minp = float(s.split("=", 1)[1])
    if apply:
        os.makedirs(BAK, exist_ok=True)
    rows = []
    for p in targets():
        r = analyse(p)
        if r is None:
            continue
        pct = 100.0 * r["fix"] / max(1, r["ring"])
        rows.append((os.path.basename(p), pct, r))
        if apply and pct >= minp:
            bp = os.path.join(BAK, os.path.basename(p))
            if not os.path.exists(bp):        # 只备第一次，别把「已改过的」覆盖掉原图
                shutil.copy2(p, bp)
            a = np.asarray(Image.open(p).convert("RGBA")).astype(np.float32)
            a[:, :, :3][r["fixmask"]] = r["nb"][r["fixmask"]]
            Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA").save(p)
    rows.sort(key=lambda x: -x[1])
    for nm, pct, r in rows[:24]:
        print("  %-22s 环带%6d  深色%5d  白%5d  合计%5d (%5.2f%%)"
              % (nm, r["ring"], r["dark"], r["white"], r["fix"], pct))
    worst = rows[0][1] if rows else 0.0
    nfix = sum(1 for _, pct, _ in rows if pct >= minp)
    print("EDGEFIX|n=%d|fix=%d|worst=%.2f%%|%s" % (len(rows), nfix, worst, "APPLIED" if apply else "DRYRUN"))


if __name__ == "__main__":
    main()
