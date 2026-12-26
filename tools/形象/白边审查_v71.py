# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-26 | 白边审查 v71：暗底实图 + 可量化三项（毛刺/白边占比/半透明亮晕）
r"""为什么旧 白边判据.py v0.4 会漏：
  它只在 alpha>=200、距透明<=2px 的像素上量「轮廓色 vs 内侧亮白参照色」的跳变中位数 M，
  且把内侧参照 lum<165 的亮白（白裙/白衬衫/白马）整段排除。
  结果：白衬衫肩线被咬出的白发齿与内侧同色，跳变≈0；骑兽腿间成块的白色背景
  也不是「轮廓 vs 内侧」的跳变；alpha 带很宽的半透明图 edge.sum() 不足直接被跳过。
  所以旧判据只报 walk8_11，肉眼暗底实查却能看到 sp12 少年系列的大片白齿/白底。
  （旧判据仍保留不动，它查的是描边/内侧跳变；本脚本查的是「轮廓外形」与「亮白残片」。）

三项口径（对配色无感或弱感，白衬衫/白马是否误报由回归基线把关）：
  spike  3x3 开运算削掉的 1px 尖刺 / 轮廓长       —— 查锯齿毛刺
  bw     距透明<=1px 的 alpha>=128 像素里，亮白中性像素占比（lum>=190, 饱和<=28）
                                                   —— 查轮廓上的白边/白底残片（白马/白裙会天然偏高）
  semi   alpha 25..199 里亮白中性像素占比          —— 查半透明白晕
判定：
  A) sp12 修复回归（19 张）：存在 _bak 旧图时尺寸/包围盒底不变；spike <= 0.06；
     其中 wave_12、APK/bundle ridef_12 另要求 bw（旧 .252/.550/.507 -> 新 .045/.286/.204）
     不再高于 0.32。全部满足才算 PASS。
  B) 全量嫌疑扫描（非 expr_ 的 sprite）：spike > 0.06 入嫌疑榜，输出暗底拼图供人眼复核；
     只报告不直接判 FAIL，因为局部立绘/道具的毛发、飘带天然有尖。
用法：
  E:\Python313\python.exe -X utf8 tools\形象\白边审查_v71.py
尾行 EDGEVIEW71|sp12=19/19|susp=N|top=...|PASS/FAIL
"""
import glob, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_erosion, binary_dilation

ROOT = r"F:\Daodao"
BUN = os.path.join(ROOT, r"src\桌面分身\_bundle")
APK = os.path.join(ROOT, r"src\_apk\assets")
BAK = os.path.join(ROOT, r"_bak\白边v71_20261226")
OUTDIR = os.path.join(ROOT, r"形象\白边修复_20261226\view")
ST = np.ones((3, 3), bool)
SPRITE_PAT = ("face_", "stand_", "walk8_", "wave_", "ride_", "expr_",
              "mount_", "ball", "scene_", "peek_", "_walk")

SP12_APK = ["stand_12.png", "expr_12_happy.png", "expr_12_sad.png", "expr_12_angry.png",
            "expr_12_sleep.png", "wave_12.png", "ride_12.png", "ridef_12.png"]
SP12_BUN = ["face_12.png"] + ["walk8_12_%d.png" % i for i in range(1, 9)] + ["ride_12.png", "ridef_12.png"]
BW_GUARD = {("apk", "wave_12.png"): 0.32, ("apk", "ridef_12.png"): 0.32, ("bundle", "ridef_12.png"): 0.32}


def bbox40(im):
    a = np.asarray(im.convert("RGBA"))[:, :, 3]
    ys, xs = np.where(a >= 40)
    if len(xs) == 0:
        return None
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def metrics(p):
    a = np.asarray(Image.open(p).convert("RGBA")).astype(np.float32)
    rgb, al = a[:, :, :3], a[:, :, 3]
    m = al >= 128
    if m.sum() < 400:
        return None
    er = binary_erosion(m, ST)
    edge = m & ~er
    op = binary_dilation(er, ST)
    spike = float((m & ~op).sum()) / max(1, int(edge.sum()))
    lum = rgb.mean(axis=2)
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    near = binary_dilation(al < 40, ST) & m
    bw = float((near & (lum >= 190) & (sat <= 28)).sum()) / max(1, int(near.sum()))
    semi_mask = (al >= 25) & (al < 200)
    semi = float((semi_mask & (lum >= 190) & (sat <= 30)).sum()) / max(1, int(semi_mask.sum()))
    return spike, bw, semi


def sheet(items, out):
    cw, ch, cols = 190, 250, 6
    rows = (len(items) + cols - 1) // cols
    sh = Image.new("RGB", (cw * cols, ch * rows), (20, 22, 28))
    d = ImageDraw.Draw(sh)
    for i, (p, nm, sp) in enumerate(items):
        im = Image.open(p).convert("RGBA")
        im.thumbnail((cw - 8, ch - 26), Image.LANCZOS)
        x = (i % cols) * cw + (cw - im.width) // 2
        y = (i // cols) * ch + 22 + (ch - 22 - im.height) // 2
        sh.paste(im, (x, y), im)
        d.text(((i % cols) * cw + 4, (i // cols) * ch + 4), "%s %.3f" % (nm, sp), fill=(255, 220, 130))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sh.save(out)


def main():
    checks = []      # (ok, sub, nm, note)
    for sub, base, names in (("apk", APK, SP12_APK), ("bundle", BUN, SP12_BUN)):
        for nm in names:
            p = os.path.join(base, nm)
            if not os.path.exists(p):
                checks.append((False, sub, nm, "missing")); continue
            mt = metrics(p)
            if mt is None:
                checks.append((False, sub, nm, "too small")); continue
            spike, bw, semi = mt
            ok = spike <= 0.06
            note = "spike=%.3f bw=%.3f semi=%.3f" % (spike, bw, semi)
            bp = os.path.join(BAK, sub, nm)
            if os.path.exists(bp):
                o, n = Image.open(bp), Image.open(p)
                ob, nb = bbox40(o), bbox40(n)
                ow0, oh0 = ob[2] - ob[0], ob[3] - ob[1]
                same = (o.size == n.size and nb is not None and abs(nb[3] - ob[3]) <= 1
                        and abs((nb[2] - nb[0]) - ow0) <= max(8, int(ow0 * 0.05))
                        and abs((nb[3] - nb[1]) - oh0) <= max(2, int(oh0 * 0.02)))
                ok = ok and same
                if not same:
                    note += " 尺寸/底变化=%s->%s" % (ob, nb)
            g = BW_GUARD.get((sub, nm))
            if g is not None and bw > g:
                ok = False; note += " bw>%.2f" % g
            checks.append((ok, sub, nm, note))

    # 全量嫌疑扫描
    sus = []
    total = 0
    for base in (BUN, APK):
        for p in sorted(glob.glob(os.path.join(base, "*.png"))):
            nm = os.path.basename(p)
            if not nm.startswith(SPRITE_PAT) or nm.startswith("expr_"):
                continue
            mt = metrics(p)
            if mt is None:
                continue
            total += 1
            if mt[0] > 0.06:
                sus.append((mt[0], nm, p, mt[1]))
    sus.sort(reverse=True)
    if sus:
        sheet([(p, nm, sp) for sp, nm, p, _ in sus[:12]],
              os.path.join(OUTDIR, "自动审查_暗底嫌疑_20261226.png"))

    npass = sum(1 for c in checks if c[0])
    for ok, sub, nm, note in checks:
        if not ok:
            print("  FAIL %-7s %-20s %s" % (sub, nm, note))
    top = "%s(%.3f)" % (sus[0][1], sus[0][0]) if sus else "none"
    print("嫌疑榜(非expr, spike>0.06) n=%d/%d:" % (len(sus), total))
    for sp, nm, _, bw in sus[:12]:
        print("   %-22s spike=%.3f bw=%.3f" % (nm, sp, bw))
    print("EDGEVIEW71|sp12=%d/%d|susp=%d|top=%s|%s" % (
        npass, len(checks), len(sus), top, "PASS" if npass == len(checks) else "FAIL"))
    return 0 if npass == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())