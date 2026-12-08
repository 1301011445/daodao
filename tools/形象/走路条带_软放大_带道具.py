# -*- coding: utf-8 -*-
"""走路条带软放大 v2（带道具）· 2026-12-08
v1 的问题：法杖/剑跟着下半身一起被拉，一放就断成两截。
v2 先认「细长竖直道具」：某一行里宽度 ≤7px、且这条细线在竖直方向连续 ≥40% 身高、离身体中线 >18px，
把这些像素的位移强制为 0（原样盖回去），只让身体下半身形变。

用法：python -X utf8 走路条带_软放大_带道具.py 9 10
"""
import os, sys
import numpy as np
from PIL import Image

A = r"F:\Daodao\src\_apk\assets"
OUT = r"F:\Daodao\_diag_look"


def hem_of(a):
    al = a[..., 3] > 60
    H = a.shape[0]
    widths = np.array([(np.where(al[y])[0].max() - np.where(al[y])[0].min() + 1) if al[y].any() else 0
                       for y in range(H)])
    maxw = widths.max()
    for y in range(H - 1, 0, -1):
        if widths[y] > maxw * 0.5:
            return y
    return int(H * 0.62)


def prop_mask(a):
    """细长竖直道具（法杖/剑/伞柄）：逐行找窄连通段，跨行累计"""
    al = a[..., 3] > 40
    H, W = al.shape
    body_x = np.where(al.any(0))[0]
    cx = (body_x.min() + body_x.max()) / 2.0
    votes = np.zeros((H, W), bool)
    for y in range(H):
        row = al[y]
        if not row.any():
            continue
        x = 0
        while x < W:
            if row[x]:
                x0 = x
                while x < W and row[x]:
                    x += 1
                w = x - x0
                c = (x0 + x - 1) / 2.0
                if 1 <= w <= 7 and abs(c - cx) > 18:
                    votes[y, x0:x] = True
            else:
                x += 1
    # 只在竖直方向够长（≥40% 高）的列才算道具
    col_cnt = votes.sum(0)
    keep_cols = col_cnt >= 0.40 * H
    mask = np.zeros_like(votes)
    mask[:, keep_cols] = votes[:, keep_cols]
    return mask, int(cx)


def warp_legs(a, y0, amp, phase, pmask):
    """两腿反向错步：左半身 +amp、右半身 −amp，中线用 tanh 平滑过渡，无硬接缝"""
    H, W = a.shape[:2]
    ys = np.arange(H)[:, None]
    t = np.clip((ys - y0) / float(max(1, H - y0)), 0, 1) ** 1.3
    xs = np.arange(W)[None, :]
    body_x = np.where((a[..., 3] > 40).any(0))[0]
    cx = (body_x.min() + body_x.max()) / 2.0
    halfw = max(6.0, (body_x.max() - body_x.min()) / 4.0)
    sgn = np.tanh((xs - cx) / halfw)
    dx_map = amp * t * sgn * np.sin(phase)
    dx_map = np.where(pmask, 0.0, dx_map)
    src_x = np.clip(xs + dx_map, 0, W - 1).astype(np.float32)
    x0 = np.floor(src_x).astype(np.int32)
    x1 = np.clip(x0 + 1, 0, W - 1)
    fx = (src_x - x0)[..., None]
    row = np.broadcast_to(ys, (H, W))
    p0 = a[row, x0].astype(np.float32)
    p1 = a[row, x1].astype(np.float32)
    return (p0 * (1 - fx) + p1 * fx).astype(np.uint8)


def warp_body(a, y0, amp_scale, amp_shift, phase, pmask):
    H, W = a.shape[:2]
    ys = np.arange(H)[:, None]
    t = np.clip((ys - y0) / float(max(1, H - y0)), 0, 1) ** 1.5
    xs = np.arange(W)[None, :]
    body_x = np.where((a[..., 3] > 40).any(0))[0]
    cx = (body_x.min() + body_x.max()) / 2.0
    s = amp_scale * np.sin(phase) * t
    dx = amp_shift * np.sin(phase) * t
    src_x = cx + (xs - cx) * (1.0 - s) - dx
    dx_map = (src_x - xs)
    # 道具像素：位移归零（原样保留）
    frozen = pmask
    dx_map = np.where(frozen, 0.0, dx_map)
    src_x = xs + dx_map
    src_x = np.clip(src_x, 0, W - 1).astype(np.float32)
    x0 = np.floor(src_x).astype(np.int32)
    x1 = np.clip(x0 + 1, 0, W - 1)
    fx = (src_x - x0)[..., None]
    row = np.broadcast_to(ys, (H, W))
    p0 = a[row, x0].astype(np.float32)
    p1 = a[row, x1].astype(np.float32)
    out = p0 * (1 - fx) + p1 * fx
    return out.astype(np.uint8)


def band_stats(frames):
    wid, cxx = [], []
    for f in frames:
        a = np.array(f)
        al = a[..., 3]
        ys = np.where(al > 40)[0]
        bot = ys.max()
        bm = al[max(0, bot - 6):bot + 1, :] > 40
        cols = np.where(bm.any(axis=0))[0]
        wid.append(int(cols.max() - cols.min() + 1))
        cxx.append((cols.min() + cols.max()) / 2.0)
    return min(wid), max(wid), max(cxx) - min(cxx)


def build(sp, amp_scale, amp_shift):
    im = Image.open(os.path.join(A, "walk8_%d.png" % sp)).convert("RGBA")
    w = im.width // 8
    frames = []
    for i in range(8):
        a = np.array(im.crop((i * w, 0, (i + 1) * w, im.height)))
        y0 = hem_of(a)
        pm, _ = prop_mask(a)
        out = warp_body(a, y0, amp_scale, amp_shift, 2 * np.pi * i / 8, pm)
        frames.append(Image.fromarray(out, "RGBA"))
    return frames


def preview(frames, path):
    w, h = frames[0].size
    out = Image.new("RGBA", (w * 4, h * 2), (250, 250, 250, 255))
    for i, f in enumerate(frames):
        bg = Image.new("RGBA", (w, h), (250, 250, 250, 255))
        bg.alpha_composite(f)
        out.paste(bg, ((i % 4) * w, (i // 4) * h))
    out.convert("RGB").save(path)


def build_legs(sp, amp):
    im = Image.open(os.path.join(A, "walk8_%d.png" % sp)).convert("RGBA")
    w = im.width // 8
    frames = []
    for i in range(8):
        a = np.array(im.crop((i * w, 0, (i + 1) * w, im.height)))
        y0 = hem_of(a)
        pm, _ = prop_mask(a)
        frames.append(Image.fromarray(warp_legs(a, y0, amp, 2 * np.pi * i / 8, pm), "RGBA"))
    return frames


def main_legs():
    sps = [int(x) for x in sys.argv[2:]] or [9]
    os.makedirs(OUT, exist_ok=True)
    for sp in sps:
        im0 = Image.open(os.path.join(A, "walk8_%d.png" % sp)).convert("RGBA")
        h = im0.height
        target = h * 0.08
        best = None
        for amp in [10, 14, 18, 24, 30, 38]:
            fr = build_legs(sp, amp)
            lo, hi, cd = band_stats(fr)
            if best is None or (hi - lo) > (best[3] - best[2]):
                best = (amp, fr, lo, hi, cd)
            if hi - lo >= target:
                break
        amp, fr, lo, hi, cd = best
        print("sp%d 错步 横向=%dpx 带宽 %d~%d 极差 %.2f%%高 中心摆 %.0fpx" %
              (sp, amp, lo, hi, 100.0 * (hi - lo) / h, cd))
        preview(fr, os.path.join(OUT, "错步_%d号.png" % sp))
        for i, f in enumerate(fr):
            f.save(os.path.join(OUT, "_legs_%d_%d.png" % (sp, i + 1)))


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "legs":
        return main_legs()
    os.makedirs(OUT, exist_ok=True)
    for sp in sps:
        im0 = Image.open(os.path.join(A, "walk8_%d.png" % sp)).convert("RGBA")
        w = im0.width // 8
        a0 = np.array(im0.crop((0, 0, w, im0.height)))
        pm, cx = prop_mask(a0)
        print("sp%d 道具像素 %d 个（占画面 %.1f%%），身体中线 x=%d" % (sp, int(pm.sum()), 100.0 * pm.sum() / pm.size, cx))
        h = im0.height
        target = h * 0.08
        best = None
        for sc in [0.14, 0.20, 0.26, 0.34, 0.42, 0.50]:
            for sh in [0, 4, 8, 12]:
                fr = build(sp, sc, sh)
                lo, hi, cd = band_stats(fr)
                if hi - lo >= target:
                    best = (sc, sh, fr, lo, hi, cd); break
            if best: break
        if not best:
            sc, sh = 0.50, 12
            fr = build(sp, sc, sh); lo, hi, cd = band_stats(fr)
            best = (sc, sh, fr, lo, hi, cd)
        sc, sh, fr, lo, hi, cd = best
        print("sp%d 软放大 横向=%.2f 摆动=%dpx 带宽 %d~%d 极差 %.2f%%高 中心摆 %.0fpx" %
              (sp, sc, sh, lo, hi, 100.0 * (hi - lo) / h, cd))
        preview(fr, os.path.join(OUT, "带道具_%d号.png" % sp))
        for i, f in enumerate(fr):
            f.save(os.path.join(OUT, "_eq_%d_%d.png" % (sp, i + 1)))


if __name__ == "__main__":
    main()
