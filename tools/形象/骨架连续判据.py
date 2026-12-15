# -*- coding: utf-8 -*-
"""骨架连续判据 v1.0（2026-12-09）
今日学习：Spine 双骨 IK + 走路四关键姿势，落到「八帧走路条带」的像素级判据。
来源：
  http://hi.esotericsoftware.com/spine-ik-constraints   （双骨 IK：腿=大腿+小腿，目标=脚，stretch 关 → 骨长不变；softness 防过冲）
  https://irendering.net/creating-a-walk-cycles-animation-in-blender-with-irender/ （每步 4 姿势：contact/down/passing/up；down 身体最低、up 最高）
  https://create.roblox.com/docs/tutorials/use-case-tutorials/animation/creating-an-animation （contact/low/passing/high 与髋高变化）

判据（全部可在条带上直接量，不猜解剖）：
  C1 一个 8 帧循环里头顶（身高）必须有 2 个波谷 + 2 个波峰（两次 down/两次 up）
  C2 相邻帧头顶变化 ≤ 2% 条带高（迈步不能带整只头突跳，对应 IK softness 的意义）
  C3 每帧脚簇数 ∈ {1,2}，且 8 帧里「两脚分开」至少 2 帧（contact 姿势存在）
  C4 同侧脚中心相邻帧跳变 ≤ 5% 条带高（防骨点横跳）
末行：BONECONT|sp=n|pass=|fail=|PASS/FAIL
用法：python -X utf8 骨架连续判据.py [sp ...]
"""
import os
import sys

import numpy as np
from PIL import Image

A = r"F:\Daodao\src\_apk\assets"
CS = r"F:\Daodao\src\桌面分身\pet.cs"
REF_AMP = 0.010   # C1 起伏幅度下限：1% 高
REF_D = 0.020     # C2 相邻帧头顶跳变上限：2% 高
REF_J = 0.050     # C4 同侧脚跳变上限：5% 高
BODY_H = 144.0    # 八帧素材标准身高（走路判据 H）


def rig_bob():
    """运行时起伏参数。素材帧头顶是死的（原地循环，量出来 0–1%），
    真起伏由 pet.cs DrawWalkFrames 里的 bob 提供，所以判据必须读代码，
    否则拿静态素材当运行时会误报（同 2026-12-03 B6 的教训）。"""
    import io
    import re
    txt = io.open(CS, encoding="utf-8", errors="ignore").read()
    m = re.search(r"float bob = -([0-9.]+)f \* riseBob", txt)
    bob = float(m.group(1)) if m else 0.0
    has_wave = "Math.Abs((float)Math.Sin(ph * (float)Math.PI / 4f))" in txt
    ankle = "wB = 1f - fyW / 0.74f" in txt
    r1 = (bob / BODY_H) >= REF_AMP
    r2 = has_wave
    r3 = ankle
    r4 = bob <= 4.0
    print("RIGBOB 起伏系数 %.1fpx = %.2f%% 身高  两峰两谷 %s  脚踝钉地 %s  幅度≤4px %s" %
          (bob, 100.0 * bob / BODY_H, "有" if has_wave else "无", "是" if ankle else "否", "是" if r4 else "否"))
    return dict(bob=bob, amp=bob / BODY_H, r1=r1, r2=r2, r3=r3, r4=r4)


def series(path):
    im = Image.open(path).convert("RGBA")
    a = np.array(im)
    W = im.width // 8
    heads, clusters = [], []
    for i in range(8):
        f = a[:, i * W:(i + 1) * W]
        al = f[..., 3]
        ys = np.where(al > 40)[0]
        if len(ys) == 0:
            return None
        heads.append(int(ys.min()))
        bot = ys.max()
        band = al[max(0, bot - 6):bot + 1, :] > 40
        mask = band.any(axis=0)
        cs, s = [], None
        for x in range(len(mask)):
            if mask[x] and s is None:
                s = x
            elif not mask[x] and s is not None:
                if x - s >= 2:
                    cs.append((s + x - 1) / 2.0)
                s = None
        if s is not None:
            cs.append((s + len(mask) - 1) / 2.0)
        clusters.append(cs)
    return heads, clusters, a.shape[0], W


def extrema(v):
    """循环序列上的局部极值个数（严格大于/小于两侧）"""
    n = len(v)
    peaks = valleys = 0
    for i in range(n):
        p, c, nx = v[(i - 1) % n], v[i], v[(i + 1) % n]
        if c > p and c > nx:
            peaks += 1
        if c < p and c < nx:
            valleys += 1
    return peaks, valleys


def main():
    sps = [int(x) for x in sys.argv[1:]]
    if not sps:
        sps = sorted(int(f[6:-4]) for f in os.listdir(A)
                     if f.startswith("walk8_") and f.endswith(".png") and f[6:-4].isdigit())
    p = f_ = 0
    for sp in sps:
        fp = os.path.join(A, "walk8_%d.png" % sp)
        if not os.path.exists(fp):
            continue
        r = series(fp)
        if not r:
            print("FAIL sp%-2d 条带读不出" % sp)
            f_ += 1
            continue
        heads, clusters, H, W = r
        amp = (max(heads) - min(heads)) / float(H)
        pk, vl = extrema(heads)
        dmax = max(abs(heads[(i + 1) % 8] - heads[i]) for i in range(8)) / float(H)
        nbad = sum(1 for c in clusters if len(c) not in (1, 2))
        split = sum(1 for c in clusters if len(c) == 2)

        # 同侧脚：按相对身体中线左右归并
        cx = []
        for c in clusters:
            if c:
                cx.append(sum(c) / len(c))
        body = float(np.mean(cx)) if cx else 0.0
        L, R = [], []
        for c in clusters:
            for v in c:
                (L if v < body else R).append(v)
        jmax = 0.0
        for g in (L, R):
            if len(g) >= 2:
                for i in range(1, len(g)):
                    jmax = max(jmax, abs(g[i] - g[i - 1]))
        jr = jmax / float(H)

        # C5（2026-12-15 骨架优化日新增·诊断项，不计入 pass/fail）：
        # 底带「道具岛」——宽度 ≤8px 且离主体 ≥6px 的孤立段。有岛的形象分腿一挪就
        # 被算成 3~4 簇（sp11 真跑 8.7%~21% 假跳），必须先按实物分腿再谈判据。
        band = np.array(Image.open(fp).convert("RGBA"))[:, :, 3]
        isl = 0
        for i in range(8):
            f = band[:, i * W:(i + 1) * W]
            ys = np.where(f > 40)[0]
            if len(ys) == 0:
                continue
            bot = ys.max()
            mask = (f[max(0, bot - 12):bot + 1] > 40).any(axis=0)
            segs, s0 = [], None
            for x in range(len(mask)):
                if mask[x] and s0 is None:
                    s0 = x
                elif not mask[x] and s0 is not None:
                    if x - s0 >= 2:
                        segs.append((s0, x - 1))
                    s0 = None
            if s0 is not None:
                segs.append((s0, len(mask) - 1))
            if len(segs) >= 2:
                keep = max(segs, key=lambda q: q[1] - q[0])
                for a0, a1 in segs:
                    if (a0, a1) == keep:
                        continue
                    if (a1 - a0 + 1) <= 8 and min(abs(a0 - keep[1]), abs(keep[0] - a1)) >= 6:
                        isl += 1

        ok = (amp >= REF_AMP) and (pk == 2 and vl == 2) and (dmax <= REF_D) \
             and (nbad == 0) and (split >= 2) and (jr <= REF_J)
        print("%s sp%-2d 起伏 %4.1f%% 峰%d谷%d 相邻头跳 %4.1f%% 脚簇异常%d 分开%d帧 脚横跳 %4.1f%% 岛%d" %
              ("PASS" if ok else "FAIL", sp, amp * 100, pk, vl, dmax * 100, nbad, split, jr * 100, isl))
        p += 1 if ok else 0
        f_ += 0 if ok else 1
    print("BONECONT|sp=%d|pass=%d|fail=%d|%s" % (p + f_, p, f_, "PASS" if f_ == 0 else "FAIL"))
    return 0 if f_ == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
