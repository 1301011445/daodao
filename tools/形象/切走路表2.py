# -*- coding: utf-8 -*-
"""把大模型出的 8 格走路精灵表切成 8 张 RGBA 帧（Q-241）
- 白底：从四边膨胀法去背景（白袍内部的白保留）
- 阴影：脚下一层很淡的中性灰也一并吃掉（S 低、亮度 150~250、且在内容底 15% 区域）
- 统一：八帧内容高等高、脚底对齐到各自图底
用法：python -X utf8 切走路表2.py <表.png> <species> [输出目录]
"""
import sys, os, shutil
import numpy as np
from PIL import Image
from scipy import ndimage

def cut_cell(cell):
    a = np.asarray(cell.convert("RGB")).astype(np.float32)
    L = a.max(axis=2)
    mxc = a.max(axis=2); mnc = a.min(axis=2)
    S = (mxc - mnc)                      # 粗略饱和度（0~255）
    whiteish = (L > 232) & (S < 14)   # 这张表的背景是 236~252 的浅灰渐变（脚下还压着淡影），阈值再放宽一档
    lab, n = ndimage.label(whiteish)
    border = set(np.unique(np.concatenate([lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]])))
    border.discard(0)
    bg = np.isin(lab, list(border))
    alpha = np.where(bg, 0, 255).astype(np.uint8)
    # 边界 1px 羽化：紧贴背景的非背景像素给半透明，去掉硬切口
    er = ndimage.binary_erosion(bg, iterations=1)
    fringe = bg & ~er
    a2 = alpha.copy()
    a2[bg] = 0
    edge = (~bg) & ndimage.binary_dilation(bg, iterations=1)
    a2[edge] = 170
    # 2026-12-07：脚下的淡投影。它在人物轮廓之外、饱和度极低、亮度偏高；
    # 用"实心轮廓"（填洞后的 alpha>200）把它挡在外面，衣摆里的白衬里因为被填进洞内，不会被误删。
    body = a2 > 200
    filled = ndimage.binary_fill_holes(body)
    H = a2.shape[0]
    lowband = np.zeros_like(body)
    lowband[int(H * 0.78):, :] = True
    shadow = (~filled) & (a2 > 0) & lowband & (S < 40) & (L > 130)
    a2[shadow] = 0
    # 2026-12-07：脚下还剩一片"发白的地面"——键背景时它被当成人物留下了。
    # 在下方 22% 里，凡是低饱和的浅色、且连到左右/下边界的那一坨，一律吃掉（靴子是深色，不会误伤）。
    M = lowband & (S < 34) & (L > 150)
    lab2, n2 = ndimage.label(M)
    kill = set()
    if n2 > 0:
        kill |= set(np.unique(lab2[-1, :]))          # 下边界
        kill |= set(np.unique(lab2[:, 0]))           # 左边界
        kill |= set(np.unique(lab2[:, -1]))          # 右边界
    kill.discard(0)
    if kill:
        a2[np.isin(lab2, list(kill))] = 0
    out = np.dstack([a.astype(np.uint8), a2])
    return out, (S, L)

def drop_shadow(rgba):
    a = rgba[:, :, :3].astype(np.float32)
    al = rgba[:, :, 3]
    mxc = a.max(axis=2); mnc = a.min(axis=2)
    S = mxc - mnc
    L = a.mean(axis=2)
    ys = np.where(al > 20)[0]
    if len(ys) == 0:
        return rgba
    h = ys.max() - ys.min() + 1
    y0 = ys.min() + int(h * 0.85)
    m = np.zeros_like(al, dtype=bool)
    m[y0:, :] = True
    soft = m & (S < 14) & (L > 120) & (L < 246)
    rgba = rgba.copy()
    rgba[soft, 3] = 0
    return rgba

def main():
    src = sys.argv[1]
    sp = sys.argv[2]
    outdir = sys.argv[3] if len(sys.argv) > 3 else r"F:\Daodao\src\桌面分身\_bundle"
    im = Image.open(src).convert("RGB")
    W, H = im.size
    cw = W // 8
    cells = []
    for i in range(8):
        c = im.crop((i * cw, 0, (i + 1) * cw, H))
        rgba, _ = cut_cell(c)
        # rgba = drop_shadow(rgba)   # 2026-12-07：投影本来就被白键吃掉了，这一步反而误删靴子和衣摆，停用
        ys, xs = np.where(rgba[:, :, 3] > 100)   # 用 100 而不是 20：极淡的残留投影不参与取框
        if len(ys) == 0:
            print("cell", i, "空"); return 1
        box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        cells.append((rgba, box))
    hmax = max(b[3] - b[1] for _, b in cells)
    outs = []
    for i, (rgba, b) in enumerate(cells):
        crop = Image.fromarray(rgba[b[1]:b[3], b[0]:b[2]])
        k = hmax / float(crop.height)
        # 2026-12-07：大模型八格的人高不齐（本张 455~536），不拉平的话播放时一帧大一小。
        # 逐帧等比拉到同一内容高，脚底再对齐图底；自然的下沉交给运行时 bob，不靠素材高低。
        if abs(k - 1) > 0.004:
            crop = crop.resize((max(1, round(crop.width * k)), hmax), Image.LANCZOS)
        # 左右留 6px 透明边，避免贴边
        pad = 6
        canvas = Image.new("RGBA", (crop.width + pad * 2, crop.height + pad * 2), (0, 0, 0, 0))
        canvas.paste(crop, (pad, pad))
        outs.append(canvas)
        print("  frame", i + 1, "content", b[2] - b[0], "x", b[3] - b[1], "->", canvas.size, "k=%.3f" % k)
    bak = os.path.join(outdir, "_bak_walk8_%s" % sp)
    os.makedirs(bak, exist_ok=True)
    for i, im2 in enumerate(outs, 1):
        dst = os.path.join(outdir, "walk8_%s_%d.png" % (sp, i))
        if os.path.exists(dst) and not os.path.exists(os.path.join(bak, os.path.basename(dst))):
            shutil.copy2(dst, bak)
        im2.save(dst)
    print("切完 8 张 ->", outdir, "备份 ->", bak)
    return 0

if __name__ == "__main__":
    sys.exit(main())
