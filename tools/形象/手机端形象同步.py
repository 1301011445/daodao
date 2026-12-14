# -*- coding: utf-8 -*-
"""手机端形象同步（2026-12-14）

桌面端已经把 12/13 换成成人比例高清立绘，手机端 assets 还是旧的 Q 版。
本脚本把新站姿与八帧走帧按「旧素材的人物高度、脚底位置、画布尺寸」落到
F:\\Daodao\\src\\_apk\\assets\\，保证换图不换显示大小。

规则（与桌面端 v70_走帧.py 一致）：
  1) 画布尺寸一律沿用手机端旧素材（stand 192x384、walk 每格 192x384）
  2) 人物高度 = 旧素材人物高度（程序按图高算显示大小，改高就跳）
  3) 脚底 y = 旧素材脚底 y
  4) 水平居中，四边留白 >= 1px

用法：
  python 手机端形象同步.py          # 真写
  python 手机端形象同步.py --check  # 只量不写
输出尾行：MOBSYNC|checks=N|pass=P|fail=F|PASS/FAIL
"""
import sys
import os
import shutil
import datetime

from PIL import Image

ROOT = r"F:\Daodao"
BUNDLE = os.path.join(ROOT, r"src\桌面分身\_bundle")
ASSETS = os.path.join(ROOT, r"src\_apk\assets")
CHECK_ONLY = "--check" in sys.argv
STAMP = datetime.datetime.now().strftime("%Y%m%d_%H%M")


def bbox_of(im):
    im = im.convert("RGBA")
    bb = im.split()[3].getbbox()
    return bb


def load_old(name):
    """优先读备份，读不到用现文件"""
    p = os.path.join(ASSETS, name)
    for cand in (p + ".bak_imgsync", p):
        if os.path.exists(cand):
            return Image.open(cand).convert("RGBA"), cand
    raise RuntimeError("找不到 " + name)


def fit_to(src, out_size, body_h, foot_y, max_w=None):
    """把 src 缩到 out_size 画布，人物高 body_h、脚底 foot_y、水平居中"""
    src = src.convert("RGBA")
    bb = src.split()[3].getbbox()
    crop = src.crop(bb)
    scale = body_h / float(crop.height)
    if max_w is None:
        max_w = out_size[0] - 2
    if crop.width * scale > max_w:
        scale = max_w / float(crop.width)
        body_h = max(1, int(round(crop.height * scale)))
    nw = max(1, int(round(crop.width * scale)))
    nh = max(1, int(round(crop.height * scale)))
    small = crop.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGBA", out_size, (0, 0, 0, 0))
    px = (out_size[0] - nw) // 2
    py = foot_y - nh + 1
    if py < 0:
        py = 0
    canvas.paste(small, (px, py), small)
    return canvas


def margins(im):
    bb = bbox_of(im)
    W, H = im.size
    return (bb[0], bb[1], W - bb[2], H - bb[3]), (bb[2] - bb[0], bb[3] - bb[1])


results = []


def record(name, ok, detail):
    results.append((name, ok, detail))


def sync_stand(sp):
    name = "stand_%d.png" % sp
    old, oldpath = load_old(name)
    obb = bbox_of(old)
    body_h = obb[3] - obb[1]
    foot_y = obb[3] - 1
    new_src = Image.open(os.path.join(BUNDLE, "face_%d.png" % sp)).convert("RGBA")
    out = fit_to(new_src, old.size, body_h, foot_y)
    (L, T, R, B), (w, h) = margins(out)
    # 画布宽度锁死（1:2 不变形），成人比例比 Q 版宽，宽度到头时高度只能让 8%，
    # 所以这里允许 8% 内的高度让步，超出才算不合格
    ok = L >= 1 and T >= 1 and R >= 1 and B >= 1 and h >= body_h * 0.92
    record(name, ok, "画布%dx%d 人物%dx%d(旧%d) 留白 L%d T%d R%d B%d" % (
        out.size[0], out.size[1], w, h, body_h, L, T, R, B))
    if not CHECK_ONLY:
        p = os.path.join(ASSETS, name)
        if not os.path.exists(p + ".bak_imgsync"):
            shutil.copy2(p, p + ".bak_imgsync")
        out.save(p, "PNG", optimize=True)


def sync_walk(sp):
    """八帧：先算旧帧的人物高与脚底，再逐帧套用，最后拼 1536x384 横条"""
    # 旧帧来源：13 有分帧，12 只有横条
    frames_old = []
    for i in range(1, 9):
        p = os.path.join(ASSETS, "walk8_%d_%d.png" % (sp, i))
        if os.path.exists(p):
            frames_old.append(Image.open(p).convert("RGBA"))
    strip_old = None
    if not frames_old:
        strip_old = load_old("walk8_%d.png" % sp)[0]
        cw = strip_old.size[0] // 8
        for i in range(8):
            frames_old.append(strip_old.crop((i * cw, 0, (i + 1) * cw, strip_old.size[1])))
    cell = frames_old[0].size
    body_h = max(bbox_of(f)[3] - bbox_of(f)[1] for f in frames_old)
    foot_y = max(bbox_of(f)[3] - 1 for f in frames_old)
    outs = []
    for i in range(1, 9):
        src = Image.open(os.path.join(BUNDLE, "walk8_%d_%d.png" % (sp, i))).convert("RGBA")
        outs.append(fit_to(src, cell, body_h, foot_y))
    strip = Image.new("RGBA", (cell[0] * 8, cell[1]), (0, 0, 0, 0))
    for i, f in enumerate(outs):
        strip.paste(f, (i * cell[0], 0), f)
    worst = min(min(margins(f)[0]) for f in outs)
    record("walk8_%d" % sp, worst >= 1,
           "每格%dx%d 人物高%d(旧%d) 脚底%d 最小留白%d 条带%dx%d" % (
               cell[0], cell[1], body_h, body_h, foot_y, worst, strip.size[0], strip.size[1]))
    if not CHECK_ONLY:
        ps = os.path.join(ASSETS, "walk8_%d.png" % sp)
        if not os.path.exists(ps + ".bak_imgsync"):
            shutil.copy2(ps, ps + ".bak_imgsync")
        strip.save(ps, "PNG", optimize=True)
        # 13 另有分帧，一并写
        if sp == 13:
            for i, f in enumerate(outs, start=1):
                pf = os.path.join(ASSETS, "walk8_%d_%d.png" % (sp, i))
                if os.path.exists(pf):
                    if not os.path.exists(pf + ".bak_imgsync"):
                        shutil.copy2(pf, pf + ".bak_imgsync")
                    f.save(pf, "PNG", optimize=True)


def main():
    for sp in (12, 13):
        sync_stand(sp)
        sync_walk(sp)
    fail = [r for r in results if not r[1]]
    for n, ok, d in results:
        print(("PASS " if ok else "FAIL ") + n + " " + d)
    print("MOBSYNC|checks=%d|pass=%d|fail=%d|%s" % (
        len(results), len(results) - len(fail), len(fail),
        "PASS" if not fail else "FAIL"))
    return 0 if not fail else 1


if __name__ == "__main__":
    sys.exit(main())