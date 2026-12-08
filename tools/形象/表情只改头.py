# -*- coding: utf-8 -*-
"""表情只改头（2026-12-08）
A8 的问题：四张表情是整身重画，姿势、手臂、下摆都跟着变，
「相对基准图变化 57%、头区只占 21%」，看上去就不是同一姿势换表情。
本工具不改脸的内容，只把范围收回来：新表情 = 基准立绘原样，仅把「脖子以上」换成表情版的那块，
于是除了五官/头发，身体逐像素一致。

用法：
  python -X utf8 表情只改头.py 8            # 预览，输出对比图与预测数字，不动文件
  python -X utf8 表情只改头.py 8 --apply    # 真写（自动备份到 _bak）
"""
import glob, os, shutil, sys, time
import numpy as np
from PIL import Image

ROOT = r"F:\Daodao"
BUN = os.path.join(ROOT, r"src\桌面分身\_bundle")
SRC = os.path.join(ROOT, r"形象\_expr_new1204")
EXP = os.path.join(ROOT, r"_expr")
BAK = os.path.join(ROOT, r"_bak\expr_headonly_" + time.strftime("%Y%m%d_%H%M"))
KEYS = ("happy", "sad", "angry", "sleep")


def rgba(p):
    return np.asarray(Image.open(p).convert("RGBA"))


def content_mask(a):
    """有 alpha 用 alpha；RGB 图（白底导出的那几张）用「离白底够远」当内容"""
    if a[:, :, 3].min() < 250:
        return a[:, :, 3] >= 200
    rgb = a[:, :, :3].astype(np.int16)
    near_white = (rgb.min(axis=2) > 243)
    return ~near_white


def bbox(m):
    ys, xs = np.where(m)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def neck_row(a):
    """轮廓宽度局部最小 + 下陷 ≥0.30（与 A1 判据 v1.2 同一口径）"""
    m = a[:, :, 3] >= 200
    x0, y0, x1, y1 = bbox(m)
    H = y1 - y0 + 1
    w = np.array([(np.where(m[y])[0].max() - np.where(m[y])[0].min() + 1) if m[y].any() else 0
                  for y in range(y0, y1 + 1)], float)
    ws = np.convolve(w, np.ones(5) / 5, mode="same")
    lo, hi = int(H * 0.08), int(H * 0.30)
    i = int(ws[lo:hi].argmin()) + lo
    left = ws[lo:i]; right = ws[i:min(len(ws), i + int(H * 0.06))]
    if left.size < 3 or right.size < 3:
        return y0 + int(H * 0.20)
    neigh = max(float(left[-max(3, len(left) // 3):].max()), float(right.max()))
    dip = (neigh - ws[i]) / max(1.0, ws[i])
    return y0 + i if dip >= 0.30 else y0 + int(H * 0.20)


def head_box(a):
    """头顶到脖子这一段的外接框（用来把表情版的那颗头搬到基准图上）"""
    m = a[:, :, 3] >= 200
    ys, xs = np.where(m)
    y0, y1 = int(ys.min()), int(ys.max())
    cut = neck_row(a) + int((y1 - y0 + 1) * 0.04)
    band = m[y0:cut]
    cols = np.where(band.any(axis=0))[0]
    return y0, cut, int(cols.min()), int(cols.max())


def build(sp):
    """把「keyed（真透明底）」的原画表情等比缩到基准立绘的包围盒，再只把头部那块 alpha 合成回去。
    直接用 RGB 黑底那几张会把黑框一起贴上来，所以源头固定取 *_keyed.png。"""
    base_p = os.path.join(BUN, "face_%d.png" % sp)
    base_img = Image.open(base_p).convert("RGBA")
    base = np.asarray(base_img)
    bm = base[:, :, 3] >= 200
    bx0, by0, bx1, by1 = bbox(bm)
    by0n, bcut, _, _ = head_box(base)
    out = []
    for k in KEYS:
        cand = [os.path.join(SRC, "expr_%d_%s_keyed.png" % (sp, k)),
                os.path.join(SRC, "expr_%d_%s_k.png" % (sp, k))]
        p = next((c for c in cand if os.path.exists(c)), None)
        if not p:
            print("  缺图", k); continue
        e = np.asarray(Image.open(p).convert("RGBA"))
        em = e[:, :, 3] >= 200
        if em.sum() < 50:
            print("  空图", p); continue
        ex0, ey0, ex1, ey1 = bbox(em)
        es = Image.fromarray(e[ey0:ey1 + 1, ex0:ex1 + 1], "RGBA").resize(
            (bx1 - bx0 + 1, by1 - by0 + 1), Image.LANCZOS)
        head = np.asarray(es)[by0n:bcut + 1, :].copy()
        # 羽化：底边（脖子）12 行渐隐，左右按头部轮廓收边，避免出现长方形拼缝
        hh = head.shape[0]
        fade = np.ones((hh, 1), np.float32)
        n = max(3, int(hh * 0.18))
        for j in range(n):
            fade[hh - n + j, 0] = 1.0 - (j + 1) / float(n)
        head[:, :, 3] = (head[:, :, 3].astype(np.float32) * fade).astype(np.uint8)
        new = Image.fromarray(base.copy(), "RGBA")
        new.alpha_composite(Image.fromarray(head, "RGBA"), dest=(bx0, by0n))
        out.append((k, p, np.asarray(new)))
    return base, bcut, out


def metrics(pairs, base_crop):
    """复算 A8 口径：相邻表情对的变化占比 + 头区集中度"""
    res = []
    for i in range(len(pairs) - 1):
        A = pairs[i]; B = pairs[i + 1]
        both = (A[:, :, 3] >= 200) | (B[:, :, 3] >= 200)
        diff = (np.abs(A[:, :, :3].astype(np.int16) - B[:, :, :3].astype(np.int16)).sum(axis=2) > 40) & both
        tot = int(diff.sum())
        head_h = int(B.shape[0] * 0.30)
        res.append((tot / max(1, int(both.sum())) * 100 if tot else 0.0,
                    float(diff[:head_h, :].sum()) / tot * 100 if tot else 0.0))
    return res


def crop_norm(a):
    m = a[:, :, 3] >= 200
    x0, y0, x1, y1 = bbox(m)
    return np.asarray(Image.fromarray(a).crop((x0, y0, x1 + 1, y1 + 1)).resize((200, 400), Image.LANCZOS))


def main():
    sp = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    apply_it = "--apply" in sys.argv
    base, cut, out = build(sp)
    print("sp%d 脖子行 %d（占身高 %.1f%%）→ 头区取到第 %d 行" % (sp, neck_row(base), 100.0 * neck_row(base) / base.shape[0], cut))
    arrs = [o[2] for o in out]
    norms = [crop_norm(a) for a in arrs]
    mtr = metrics(norms, None)
    print("  预览数字（相邻对）：变化占比 %s ｜ 头区集中度 %s" %
          ([round(x[0], 1) for x in mtr], [round(x[1]) for x in mtr]))
    # 对比图：上排原表情，下排合成
    w, h = base.shape[1], base.shape[0]
    comb = Image.new("RGB", (w * 4, h * 2), (246, 246, 246))
    for i, (k, p, new) in enumerate(out):
        a = Image.open(p).convert("RGBA"); bg = Image.new("RGB", a.size, (246, 246, 246)); bg.paste(a, (0, 0), a)
        comb.paste(bg, (i * w, 0))
        b = Image.fromarray(new, "RGBA"); bg2 = Image.new("RGB", b.size, (246, 246, 246)); bg2.paste(b, (0, 0), b)
        comb.paste(bg2, (i * w, h))
    os.makedirs(os.path.join(ROOT, "_diag_look"), exist_ok=True)
    outp = os.path.join(ROOT, r"_diag_look\表情只改头_%d号.png" % sp)
    comb.thumbnail((900, 760), Image.LANCZOS)
    comb.save(outp)
    print("  对比图", outp)
    if not apply_it:
        print("  （预览模式，未改文件；加 --apply 才写入）")
        return
    os.makedirs(BAK, exist_ok=True)
    for k, p, new in out:
        shutil.copy2(p, os.path.join(BAK, os.path.basename(p)))
        Image.fromarray(new, "RGBA").save(p, optimize=True)
        rt = os.path.join(EXP, "%s_%d.png" % (k, sp))
        if os.path.exists(rt):
            shutil.copy2(rt, os.path.join(BAK, "runtime_" + os.path.basename(rt)))
            Image.fromarray(new, "RGBA").save(rt, optimize=True)
        print("  写入", os.path.basename(p), "| 运行时", os.path.basename(rt) if os.path.exists(rt) else "无")


if __name__ == "__main__":
    main()

