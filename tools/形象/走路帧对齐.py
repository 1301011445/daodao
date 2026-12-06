# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-06 | 走路八帧脚底对齐（Q-235）
"""把 walk8_<角色>_<帧>.png 统一到同一画布、同一脚底线。

为什么要做：2026-12-06 实测 selfcheck_walk*.png，同角色各帧脚底留白 sp6 在 0–20px、
sp11 在 0–8px 之间跳，走起来人上下跳、有时脚被切。根因是八帧各自裁边后画布不一样，
渲染时又按各自画布缩放。

做法（不动像素内容，只挪位置）：
1. 画布统一成 W=max(宽)、H=max(高)+6，脚底线固定在 H-7（留 6px 底留白）
2. 每帧按 alpha>=200 的内容框水平居中、垂直把「脚底」贴到基线
3. 原图先备份到 _bak_walkalign_20261206/，再覆盖

用法：
  E:\\Python313\\python.exe -X utf8 F:\\Daodao\\tools\\形象\\走路帧对齐.py           # 只看，不写
  E:\\Python313\\python.exe -X utf8 F:\\Daodao\\tools\\形象\\走路帧对齐.py --apply    # 真写
"""
import glob, io, os, re, shutil, sys
import numpy as np
from PIL import Image

BUN = r"F:\Daodao\src\桌面分身\_bundle"
BAK = os.path.join(BUN, "_bak_walkalign_20261206")
MARGIN = 6


def bbox_from_alpha(im):
    a = np.asarray(im.convert("RGBA"))
    m = a[:, :, 3] >= 200
    if m.sum() == 0:
        return None
    ys, xs = np.where(m)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def main():
    apply = "--apply" in sys.argv
    groups = {}
    for p in sorted(glob.glob(os.path.join(BUN, "walk8_*_*.png"))):
        n = os.path.basename(p)
        m = re.match(r"walk8_(\d+)_(\d+)\.png$", n)
        if m:
            groups.setdefault(m.group(1), []).append(p)
    if not groups:
        print("没有找到 walk8_<角色>_<帧>.png")
        return 2

    bad_total = 0
    for sp, files in sorted(groups.items(), key=lambda kv: int(kv[0])):
        if len(files) < 2:
            continue
        ims = [Image.open(f).convert("RGBA") for f in files]
        boxes = [bbox_from_alpha(im) for im in ims]
        if any(b is None for b in boxes):
            print("sp%s 有空帧，跳过" % sp)
            continue
        W = max(b[2] - b[0] + 1 for b in boxes)
        Hc = max(b[3] - b[1] + 1 for b in boxes)
        H = Hc + MARGIN + 1
        before = sorted({im.height - 1 - b[3] for im, b in zip(ims, boxes)})
        gaps = []
        for f, im, b in zip(files, ims, boxes):
            content = im.crop((b[0], b[1], b[2] + 1, b[3] + 1))
            canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            x = (W - content.width) // 2
            y = H - 1 - MARGIN - (content.height - 1)
            canvas.paste(content, (x, y))
            gaps.append(H - 1 - (y + content.height - 1))
            if apply:
                os.makedirs(BAK, exist_ok=True)
                bp = os.path.join(BAK, os.path.basename(f))
                if not os.path.exists(bp):
                    shutil.copy2(f, bp)
                canvas.save(f, "PNG")
        ok = len(set(gaps)) == 1 and gaps[0] >= MARGIN
        bad_total += 0 if ok else 1
        print("sp%-2s 帧=%d 画布 %dx%d 前留白=%s → 后留白=%s %s" % (
            sp, len(files), W, H, before, gaps, "PASS" if ok else "FAIL"))
    print("WALKALIGN|%s|groups=%d|fail=%d" % ("APPLIED" if apply else "DRYRUN", len(groups), bad_total))
    return 0 if bad_total == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
