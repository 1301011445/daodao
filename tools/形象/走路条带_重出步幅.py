# -*- coding: utf-8 -*-
"""走路条带重出步幅 v1（2026-12-08）
针对「素材本身不迈步」的条带（sp1 步幅 2.08%、sp9 1.17%），
拿条带第 1 格当母版，按裙摆/胯下沿切出左右腿，两腿反相错位，
再合成 8 帧，目标脚底中心极差 ≥8% 画面高（192x384 → ≥31px）。

只写临时目录，校验满意后再覆盖 assets（避免把坏图直接打进包）。
用法：python -X utf8 走路条带_重出步幅.py 1 9
"""
import io, os, sys
import numpy as np
from PIL import Image

A = r"F:\Daodao\src\_apk\assets"
OUT = r"F:\Daodao\_diag_look"


def legs_split(a, hem_ratio=0.52):
    """按内容下沿往上找最宽的一行当裙摆/胯线，往下切两腿"""
    al = a[..., 3] > 60
    H = a.shape[0]
    widths = np.array([(np.where(al[y])[0].max() - np.where(al[y])[0].min() + 1) if al[y].any() else 0
                       for y in range(H)])
    maxw = widths.max()
    hem = int(H * hem_ratio)
    for y in range(H - 1, 0, -1):
        if widths[y] > maxw * 0.5:
            hem = y
            break
    y0 = min(H - 1, hem + 2)
    xs = np.where(al[y0:].any(0))[0]
    mid = (xs.min() + xs.max()) // 2
    legL = np.zeros_like(al); legL[y0:, :mid] = al[y0:, :mid]
    legR = np.zeros_like(al); legR[y0:, mid:] = al[y0:, mid:]
    return y0, mid, legL, legR, hem


def build(sp, stride_px, swing_px=3):
    p = os.path.join(A, "walk8_%d.png" % sp)
    im = Image.open(p).convert("RGBA")
    w = im.width // 8
    a = np.array(im)[:, 0:w]
    y0, mid, legL, legR, hem = legs_split(a)
    base = a.copy(); base[y0:, :] = 0
    bimg = Image.fromarray(base, "RGBA")

    def leg(mask):
        d = a.copy(); d[~mask, 3] = 0
        return Image.fromarray(d, "RGBA")

    limg, rimg = leg(legL), leg(legR)
    frames = []
    for i in range(8):
        ph = 2 * np.pi * i / 8
        s = np.sin(ph)
        dL = int(round(stride_px * s))
        dR = int(round(-stride_px * s))
        # 摆到前面那条腿略抬，落地那条贴地
        dYL = -int(round(swing_px * max(0.0, np.cos(ph))))
        dYR = -int(round(swing_px * max(0.0, -np.cos(ph))))
        f = Image.new("RGBA", (w, a.shape[0]), (0, 0, 0, 0))
        f.alpha_composite(bimg)
        f.alpha_composite(limg, (dL, dYL))
        f.alpha_composite(rimg, (dR, dYR))
        frames.append(f)
    return frames, hem, w, a.shape[0]


def stride_px_of(frames):
    cs = []
    for f in frames:
        a = np.array(f); al = a[..., 3]
        ys = np.where(al > 40)[0]
        bot = ys.max()
        band = al[max(0, bot - 6):bot + 1, :] > 40
        cols = np.where(band.any(axis=0))[0]
        cs.append((cols.min() + cols.max()) / 2.0)
    return float(max(cs) - min(cs))


def preview(frames, path):
    w, h = frames[0].size
    out = Image.new("RGBA", (w * 4, h * 2), (250, 250, 250, 255))
    for i, f in enumerate(frames):
        bg = Image.new("RGBA", (w, h), (250, 250, 250, 255))
        bg.alpha_composite(f)
        out.paste(bg, ((i % 4) * w, (i // 4) * h))
    out.convert("RGB").save(path)


def main():
    sps = [int(x) for x in sys.argv[1:]] or [1, 9]
    os.makedirs(OUT, exist_ok=True)
    for sp in sps:
        q = os.path.join(A, "walk8_%d.png" % sp)
        if not os.path.exists(q):
            print("sp%d 缺条带，跳过" % sp); continue
        # 逐步加步幅，直到脚底极差 ≥8% 高
        h = Image.open(q).height
        need = h * 0.08
        stride = 12; frames = None; got = 0
        while stride <= 40:
            frames, hem, w, hh = build(sp, stride)
            got = stride_px_of(frames)
            if got >= need:
                break
            stride += 2
        print("sp%d 裙摆/胯线 y=%d 步幅参数=%dpx 实测脚底极差=%.1fpx 占比=%.2f%% 目标≥%.1fpx" %
              (sp, hem, stride, got, 100 * got / hh, need))
        for i, f in enumerate(frames):
            f.save(os.path.join(OUT, "_walk_new_%d_%d.png" % (sp, i + 1)))
        preview(frames, os.path.join(OUT, "走路_%d号_重出.png" % sp))


if __name__ == "__main__":
    main()
