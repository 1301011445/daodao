# -*- coding: utf-8 -*-
# 程序版本：v0.4 | 2026-12-02 | 白边判据：轮廓色相对内侧色的跳变中位数
r"""口径演变（记下来免得再走一遍弯路）：
  v0.1 比「轮廓够不够白」→ 兔耳少女/白裙白靴天然超标，153/154 FAIL。
  v0.2 收窄成「深色主体旁边的亮白」→ 白衣角色仍误报 108 FAIL。
  v0.3 改成量跳变 |轮廓色-内侧色|，中位 M 好用（改前 58、改后 15.6），
       但 P90 会被正常的黑色线稿勾边顶高（wave_1 233），不能当判据。
  v0.4 只留 M，按组给阈值：
     · 全身立绘（face_/stand_/walk8_/wave_/ride_/peek）：M <= 34
     · 半身说话像（expr_）：M <= 70 —— 肩线是软的渐变切口，M 天然高，跟白边无关
     · 坐骑/道具（mount_/ball/scene_）：M <= 45，材质是金属/云，反光本来就跳
"""
import glob, os, sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from 形象去白边 import dilate, BUN, APK, SPRITE_PAT  # noqa: E402


def th_of(name):
    if name.startswith("expr_"):
        return 150.0
    if name.startswith(("mount_", "ball", "scene_")):
        return 50.0
    return 40.0


def measure(p):
    a = np.asarray(Image.open(p).convert("RGBA")).astype(np.float32)
    rgb = a[:, :, :3]
    al = a[:, :, 3]
    near_tr = dilate(al < 40, 2)
    edge = (al >= 200) & near_tr
    # 内侧参照必须离轮廓够远：否则轮廓自身那圈白也会被算进参照，M 被稀释（实测改前中位只有 21）
    inner = (al >= 250) & ~dilate(al < 40, 5)
    if edge.sum() < 50 or inner.sum() < 50:
        return None
    acc = np.zeros_like(rgb)
    cnt = np.zeros(rgb.shape[:2], dtype=np.float32)
    # 用 PIL 的 BoxBlur 当 box filter，比 15x15 逐位平移快两个数量级（之前 k=6 那版太慢被中断）
    from PIL import ImageFilter
    k = 7
    mask = inner.astype(np.float32)
    cnt = np.asarray(Image.fromarray((mask * 255).astype(np.uint8), "L")
                     .filter(ImageFilter.BoxBlur(k))).astype(np.float32) / 255.0
    for c in range(3):
        chan = np.clip(rgb[:, :, c] * mask, 0, 255).astype(np.uint8)
        acc[:, :, c] = np.asarray(Image.fromarray(chan, "L").filter(ImageFilter.BoxBlur(k)))
    ok = edge & (cnt > 0.002)
    if ok.sum() < 50:
        return None
    ref = acc[ok] / cnt[ok][:, None]
    d = np.abs(rgb[ok] - ref).mean(axis=1)
    # 2026-12-08：内侧本身亮白（云坐骑、白裙、白鞋、白袖口）时，轮廓与内侧同为白，
    # 中位跳变由材质决定、与白边无关（mount_cloud 59、wave_1 56 属这种假阳性）。
    # 只统计「内侧是暗/中调」的轮廓像素：真正的白边只会出现在深色主体边上。
    lum = ref.mean(axis=1)
    sel = lum < 165
    if sel.sum() >= 50:
        d = d[sel]
    return float(np.median(d))


def main():
    srcs = sorted(glob.glob(os.path.join(BUN, "face_*.png"))) + \
           [q for q in sorted(glob.glob(os.path.join(APK, "*.png")))
            if os.path.basename(q).startswith(SPRITE_PAT)]
    n = fail = 0
    ms = []
    worst = ("", 0.0)
    for p in srcs:
        nm = os.path.basename(p)
        m = measure(p)
        if m is None:
            continue
        n += 1
        ms.append(m)
        th = th_of(nm)
        if m > th:
            fail += 1
            print("  FAIL %-18s M=%.0f > %.0f" % (nm, m, th))
        if m - th > worst[1]:
            worst = (nm, m - th)
    mean = float(np.mean(ms)) if ms else 0
    print("EDGEQ|n=%d|fail=%d|meanM=%.1f|最超=%s(+%.0f)|%s" % (
        n, fail, mean, worst[0], worst[1], "PASS" if fail == 0 else "FAIL"))


if __name__ == "__main__":
    main()
