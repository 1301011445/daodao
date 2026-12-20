# -*- coding: utf-8 -*-
"""三视图归一（2026-12-20 · 云主机）
把 正 / 侧 / 背 三张立绘抠透明、按同一角色身高缩放、脚底对齐、四周留同宽透明边，
输出到 <out>/<角色>_<视图>.png。
用法：python 三视图归一.py --dir <judge_feed> --out <normalized> [--h 1600] [--pad 24] [--bg white|alpha]
"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

WHO_VIEWS = {
    "少女": {"正面": "少女_正面.png", "侧面": "少女_侧面.png", "背面": "少女_背面.png"},
    "少年": {"正面": "少年_正面.png", "侧面": "少年_侧面.png", "背面": "少年_背面.png"},
}


def matte(path):
    """返回 (rgb float, alpha 0..255 float, mode)。透明底直接用 alpha；白底抠背景并做 1px 内羽化。"""
    im = Image.open(path).convert("RGBA")
    a = np.asarray(im).astype(np.float32)
    if (a[:, :, 3] < 20).mean() > 0.02:
        return a[:, :, :3], a[:, :, 3], "alpha"
    rgb = a[:, :, :3]
    mn = rgb.min(axis=2); mx = rgb.max(axis=2)
    # 白底：近白且低色偏；连通到四边的算背景，再闭运算吃掉边上的灰晕
    near = (mn >= 240) & ((mx - mn) <= 12)
    lab, _ = ndimage.label(near)
    border = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
    bg = np.isin(lab, list(border))
    fg = ~bg
    lab2, n2 = ndimage.label(fg)
    if n2 > 1:
        sizes = ndimage.sum(fg, lab2, range(1, n2 + 1))
        fg = lab2 == (int(np.argmax(sizes)) + 1)
    # 只填「完全封闭且面积 < 400px」的小白洞（发丝环里的白点），不填衣服上的白
    holes = ndimage.binary_fill_holes(fg) & ~fg
    hl, hn = ndimage.label(holes)
    if hn:
        hs = ndimage.sum(holes, hl, range(1, hn + 1))
        small = np.isin(hl, [i + 1 for i, s in enumerate(hs) if s < 400])
        fg = fg | small
    mask = Image.fromarray((fg * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(0.8))
    al = np.clip((np.asarray(mask).astype(np.float32) - 128.0) * 2.0 + 128.0, 0, 255) * fg
    return rgb, al, "white"


def bbox(a):
    ys, xs = np.where(a > 128)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def main():
    args = sys.argv[1:]
    d = out = None; Ht = 1600; pad = 24; bgmode = "white"
    i = 0
    while i < len(args):
        if args[i] == "--dir": d = args[i + 1]; i += 2
        elif args[i] == "--out": out = args[i + 1]; i += 2
        elif args[i] == "--h": Ht = int(args[i + 1]); i += 2
        elif args[i] == "--pad": pad = int(args[i + 1]); i += 2
        elif args[i] == "--bg": bgmode = args[i + 1]; i += 2
        else: i += 1
    os.makedirs(out, exist_ok=True)
    for who, views in WHO_VIEWS.items():
        parts = {}
        for v, fn in views.items():
            p = os.path.join(d, fn)
            if not os.path.exists(p):
                print("缺", p); continue
            rgb, al, mode = matte(p)
            x0, y0, x1, y1 = bbox(al)
            h = y1 - y0 + 1
            s = Ht / float(h)
            if bgmode == "alpha":
                crop = Image.fromarray(np.dstack([rgb, al]).astype(np.uint8), "RGBA").crop((x0, y0, x1 + 1, y1 + 1))
            else:
                flat = rgb * (al[..., None] / 255.0) + 255.0 * (1 - al[..., None] / 255.0)
                crop = Image.fromarray(np.clip(flat, 0, 255).astype(np.uint8), "RGB").crop((x0, y0, x1 + 1, y1 + 1))
            nw, nh = max(1, int(round(crop.width * s))), Ht
            crop = crop.resize((nw, nh), Image.LANCZOS)
            parts[v] = (crop, mode, round(s, 4), (x1 - x0 + 1, h))
        W = max(c.width for c, _, _, _ in parts.values()) + 2 * pad
        H = Ht + 2 * pad
        for v, (crop, mode, s, src) in parts.items():
            if bgmode == "alpha":
                canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                canvas.alpha_composite(crop, ((W - crop.width) // 2, H - pad - crop.height))
            else:
                canvas = Image.new("RGB", (W, H), (255, 255, 255))
                canvas.paste(crop, ((W - crop.width) // 2, H - pad - crop.height))
            op = os.path.join(out, "%s_%s.png" % (who, v))
            canvas.save(op)
            print("NORM|%s|%s|src=%s|scale=%.4f|%s|%dx%d|bg=%s" % (who, v, src, s, mode, W, H, bgmode))


if __name__ == "__main__":
    main()