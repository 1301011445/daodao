# -*- coding: utf-8 -*-
# 程序版本：v0.1 | 2026-12-02 | 形象 A2「25% 缩略五官可辨」判据
r"""A2 自动判据：把立绘缩到 25%，在头部窗口里量梯度能量与对比度。

为什么这么量：
  桌面上人物只有 188px 高，立绘缩到 25% 再贴上去，五官是靠边缘和明暗差撑住的。
  缩略后若五官糊成一片，头部窗口里的 Laplacian 均值会明显低于脸部以外的噪点底。
  两个量都取 0-255 灰度：
    G = 头部窗口 |Laplacian| 均值（≥3.2 边缘还立得住）
    C = 头部窗口 灰度标准差（≥22 明暗差还在）
  两条都过才算 A2 PASS。

用法：E:\Python313\python.exe -X utf8 F:\Daodao\tools\形象\缩略五官判据.py
"""
import os, glob, sys
import numpy as np
from PIL import Image

BUN = r"F:\Daodao\src\桌面分身\_bundle"
TH_G = 78.0     # 2026-12-02 负对照标定：14 张真图 25% 缩略后 G 最低 81（face_13）；
                # 同图做 2px 高斯（相当于再糊一档）G 最高 74、3px 最高 51 → 阈值取 78
TH_C = 45.0     # 真图 C 最低 52，糊图基本不动（糊主要削边缘、不改明暗差），45 只当兜底
TH_R = 0.85     # 五官区/躯干区梯度比：真图最低 0.88（face_13），0.85 只防「整张都糊了还过」


def head_window(img):
    a = np.asarray(img.convert("RGBA"))
    al = a[:, :, 3] >= 200
    if al.sum() < 10:
        return None, None
    ys, xs = np.where(al)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max(), ys.max()
    h = y1 - y0 + 1
    w = x1 - x0 + 1
    # 五官窗口：身高 10%–30% 这一带（额头到下巴），横向中间 44%（只留脸，避开两侧头发）
    fy0 = y0 + int(h * 0.10)
    fy1 = y0 + int(h * 0.30)
    cx = (x0 + x1) // 2
    fx0 = max(x0, cx - int(w * 0.22))
    fx1 = min(x1, cx + int(w * 0.22))
    head = a[fy0:fy1, fx0:fx1 + 1, :3]
    # 躯干基准：胸口到腰这一段（同一宽度窗），用来当「这块画布本身的细节底噪」
    ty0 = y0 + int(h * 0.34)
    ty1 = y0 + int(h * 0.62)
    torso = a[ty0:ty1, fx0:fx1 + 1, :3]
    return head, torso


def lap(g):
    # 5 点拉普拉斯
    p = np.pad(g, 1)
    return np.abs(-4 * p[1:-1, 1:-1] + p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:])


def main():
    files = sorted(glob.glob(os.path.join(BUN, "face_*.png")))
    rows = []
    for p in files:
        nm = os.path.basename(p)
        if "_back" in nm or "_side" in nm:
            continue
        img = Image.open(p)
        small = img.resize((max(1, int(img.width * 0.25)), max(1, int(img.height * 0.25)),
                            ), Image.LANCZOS)
        win, tor = head_window(small)
        if win is None:
            rows.append((nm, None, None, None, False))
            continue
        g = np.asarray(Image.fromarray(win).convert("L"), dtype=np.float32)
        G = float(lap(g).mean())
        C = float(g.std())
        gt = np.asarray(Image.fromarray(tor).convert("L"), dtype=np.float32)
        GT = float(lap(gt).mean()) if gt.size else 1.0
        R = G / max(GT, 0.01)          # 五官区比躯干「更立得住」多少
        ok = G >= TH_G and C >= TH_C and R >= TH_R
        rows.append((nm, G, C, R, ok))

    med_g = np.median([r[1] for r in rows if r[1] is not None])
    n = len(rows)
    p = sum(1 for r in rows if r[4])
    for nm, G, C, R, ok in rows:
        print("  %s %-22s G=%s C=%s R=%s" % ("PASS" if ok else "FAIL", nm,
                                            "%.1f" % G if G is not None else "-",
                                            "%.1f" % C if C is not None else "-",
                                            "%.2f" % R if R is not None else "-"))
    print("THUMB|n=%d|pass=%d|fail=%d|medG=%.2f|%s" % (n, p, n - p, med_g,
                                                      "PASS" if p == n else "FAIL"))
    return 0 if p == n else 1


if __name__ == "__main__":
    sys.exit(main())
