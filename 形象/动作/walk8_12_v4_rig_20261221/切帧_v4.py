# -*- coding: utf-8 -*-
"""少年走路 8 帧：AI 单帧原图 → 抠白底 → 统一到 192x384、体高 342、脚底贴基线。
用法：python3 切帧_少年走路8帧.py <原图目录> <输出目录>
"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

W, H, BODY_H, BASE_Y = 192, 384, 342, 374   # 与切片_走路表.py 相同：体高342，底留白10


def cut_white(rgb):
    a = np.asarray(rgb.convert("RGB")).astype(np.int16)
    rgbim = rgb.convert("RGB")
    mn = a.min(2); mx = a.max(2)
    lum = a.astype(np.float32).mean(2)
    # 1) 连到画布边的白底：近白 + 无色偏 + 梯度小（梯度>=8 当轮廓墙，防止漫进白衬衫高光）
    g = np.abs(np.gradient(lum)[0]) + np.abs(np.gradient(lum)[1])
    cand = (mn >= 236) & ((mx - mn) <= 18) & (g < 8)
    lab, n = ndimage.label(cand)
    border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    border = border[border > 0]
    bg = np.isin(lab, border)
    # 2) 封闭的白底空洞（两腿之间、臂弯里）：在“纯白平坦块”里找——面积>=5000、
    #    亮度均值>=254、std<=1.2；衬衫高光面积小、均值 251-253、std 更大，不误挖（八帧实测）
    cand2 = (mn >= 248) & ((mx - mn) <= 8)
    lab2, n2 = ndimage.label(cand2)
    b2 = set(np.unique(np.concatenate([lab2[0], lab2[-1], lab2[:, 0], lab2[:, -1]])).tolist())
    sz2 = ndimage.sum(cand2, lab2, range(1, n2 + 1))
    for k, s in enumerate(sz2, start=1):
        if s < 5000 or k in b2:
            continue
        m = lab2 == k
        if lum[m].mean() >= 254.0 and lum[m].std() <= 1.2:
            bg |= m
    fg = ~bg
    # 3) 去掉前景里的小噪点（<0.05% 画面）
    lab3, n3 = ndimage.label(fg)
    if n3 > 1:
        sz3 = ndimage.sum(fg, lab3, range(1, n3 + 1))
        fg = np.isin(lab3, [i + 1 for i, s in enumerate(sz3) if s >= fg.size * 0.0005])
    # 4) 轻微收边 1px，压掉白边
    fg = ndimage.binary_erosion(fg, iterations=1)
    al = (fg * 255).astype(np.uint8)
    return Image.fromarray(np.dstack([np.asarray(rgbim), al]), "RGBA")


def norm(im):
    a = np.asarray(im)
    ys, xs = np.where(a[..., 3] > 40)
    body = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    bw, bh = body.size
    scale = BODY_H / float(bh)
    nw = int(round(bw * scale))
    body = body.resize((nw, BODY_H), Image.LANCZOS)
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if nw > W - 2:  # 太宽：按宽缩，保留居中（会记录告警）
        r2 = (W - 2) / float(nw)
        body = body.resize((W - 2, int(round(BODY_H * r2))), Image.LANCZOS)
        nw = W - 2
        canvas.alpha_composite(body, ((W - nw) // 2, BASE_Y - body.height))
        return canvas, True
    canvas.alpha_composite(body, ((W - nw) // 2, BASE_Y - BODY_H))
    return canvas, False


def main():
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    frames = []
    for i in range(1, 9):
        raw = Image.open(os.path.join(src, "f%d.png" % i))
        # MediaKit 已抠好（RGBA 带透明）时直接用；打印稿（RGB）才走自己的抠白底
        im = raw.convert("RGBA") if raw.mode == "RGBA" else cut_white(raw)
        f, warn = norm(im)
        frames.append(f)
        print("f%d -> 192x384 %s" % (i, "宽超限按宽缩(体高会变矮)" if warn else "体高342"))
    strip = Image.new("RGBA", (W * 8, H), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        f.save(os.path.join(out, "walk8_12_%d.png" % (i + 1)))
        strip.paste(f, (i * W, 0), f)
    strip.save(os.path.join(out, "walk8_12.png"))
    print("已写", out)


if __name__ == "__main__":
    main()