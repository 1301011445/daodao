# -*- coding: utf-8 -*-
"""形象三视图判据 v1.1（2026-12-20 · 云主机）· v1.0 留档为 形象三视图判据_v1.0.py
判「正 / 侧 / 背」三张立绘是不是同一个人、同一身高、同一套衣服、没裁切。
口径与 tools/形象/评审表A1_A10.py 的 A4 / A7 + head_ratio 同源，可直接落 F:\\Daodao\\tools\\形象\\ 。

用法：
  python 形象三视图判据.py --dir <目录> [--json out.json]
目录里放：<角色>_正面.png / <角色>_侧面.png / <角色>_背面.png（透明底 PNG 或纯白底 PNG 都可）
末行：TURN3|who=..|checks=N|pass=n|fail=n|VERDICT|h=..|dh=..|da=..|cos=..|ratio=..|dhue=..

每角色 8 门（全部有数字）：
  T1 三视图齐全         正 / 侧 / 背 三张都在
  T2 全身不裁切         每张四边留白 ≥1px
  T3 身高一致           三张角色像素高 极差/最大 ≤3%
  T4 脚底基线对齐       三张角色底边到画布底的距离 极差 ≤2px（归一后应相等）
  T5 色相一致           有色区色相直方图 余弦相似度（对正面）≥0.85
  T6 正面服装设定       少年 白上装≥50% 浅灰下装≥50% 黑鞋≥50%；少女 浅青长裙≥40% 白腰带≥20% 白鞋≥30%
  T7 头身比            正面（定妆基准）颈部最窄法 ∈ [6.5, 8.0]（硬门）；侧/背同法测得值仅记录不判（Q-237 判据测不准）
  T8 主色相不跑偏       正式彩色区圆均值色相差 ≤10°、饱和度中位差 ≤0.10、明度中位差 ≤0.10（对正面）

v1.0 → v1.1 改动（有实测依据，见 云端自审记录_20261220.md）：
  1) v1.0 的 T4「宽高比差 ≤10%」照搬 A7，但 A7 是给紧凑剪影角色的；真人比例侧面天然比正面窄
     （少年侧 0.187 vs 正 0.279 差 33%，实测永远过不了）。改成「脚底基线对齐 ≤2px」。
  2) v1.0 的 T8「Top3 主色 ΔE ≤12」按面积排序逐位相减，量化格边界一动排序就乱（实测 ΔE 88–111 假阳性）；
     改成色相圆均值 / 饱和度中位 / 明度中位三项，对独立生成的侧/背更稳。
  3) T7 明确：6.5–8.0 只判定妆正面。同一张图缩放重采样后颈部法读数会漂 0.2–0.5 头（少女背 7.31 vs 正 6.84），
     与 Q-237「头身比判据测不准」一致；侧/背只记录数字不硬判，避免拿不稳的量当门。
"""
import os, sys, json
import numpy as np
from PIL import Image
from scipy import ndimage

WHO = [
    ("少女", [("长裙 浅青", 0.42, 0.90, "cyan", 0.40), ("腰带 白", 0.30, 0.42, "white", 0.20),
             ("鞋 白", 0.90, 1.00, "white", 0.30)]),
    ("少年", [("上装 白", 0.30, 0.52, "white", 0.50), ("下装 浅灰", 0.52, 0.88, "gray", 0.50),
             ("鞋 黑", 0.88, 1.00, "black", 0.50)]),
]
VIEWS = ["正面", "侧面", "背面"]


def load_mask(path):
    """返回 (rgb float, mask bool, mode)。透明底用 alpha>=200；白底用「非近白」最大连通域。"""
    im = Image.open(path).convert("RGBA")
    a = np.asarray(im)
    if (a[:, :, 3] < 20).mean() > 0.02:
        m = a[:, :, 3] >= 200
        return a[:, :, :3].astype(np.float32), m, "alpha"
    rgb = a[:, :, :3].astype(np.int16)
    mn = rgb.min(axis=2); mx = rgb.max(axis=2)
    near = (mn >= 240) & ((mx - mn) <= 12)
    lab, _ = ndimage.label(near)
    border = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
    bg = np.isin(lab, list(border))
    fg = ~bg
    lab2, n2 = ndimage.label(fg)
    if n2 > 1:
        sizes = ndimage.sum(fg, lab2, range(1, n2 + 1))
        fg = lab2 == (int(np.argmax(sizes)) + 1)
    fg = ndimage.binary_fill_holes(fg)
    return a[:, :, :3].astype(np.float32), fg, "white"


def bbox(m):
    ys, xs = np.where(m)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def hsv_arr(rgb):
    return np.asarray(Image.fromarray(rgb.astype(np.uint8)).convert("HSV")).astype(np.float32)


def band_stats(rgb, m, y0, y1):
    x0, ty, x1, by = bbox(m)
    h = by - ty + 1
    r0 = ty + int(h * y0); r1 = ty + max(int(h * y1), int(h * y0) + 1)
    sub = m[r0:r1, x0:x1 + 1]; n = int(sub.sum())
    if n == 0:
        return None
    H = hsv_arr(rgb[r0:r1, x0:x1 + 1])
    hh = H[:, :, 0] * 360.0 / 255.0; ss = H[:, :, 1] / 255.0; vv = H[:, :, 2]
    hh, ss, vv = hh[sub], ss[sub], vv[sub]
    return dict(v=float(np.median(vv)), n=n,
                white=float(((ss <= 0.18) & (vv >= 200)).mean()),
                gray=float(((ss <= 0.18) & (vv >= 140) & (vv < 200)).mean()),
                black=float((vv < 90).mean()),
                cyan=float(((hh >= 150) & (hh <= 205) & (ss >= 0.10) & (ss <= 0.50)).mean()))


def head_ratio(m):
    """与评审表 A1 v1.2 同口径：8%–30% 区间平滑宽度曲线局部最小、下陷 ≥0.30。"""
    x0, y0, x1, y1 = bbox(m)
    H = y1 - y0 + 1
    w = np.array([(np.where(m[y])[0].max() - np.where(m[y])[0].min() + 1) if m[y].any() else 0
                  for y in range(y0, y1 + 1)], float)
    ws = np.convolve(w, np.ones(5) / 5, mode="same")
    lo, hi = int(H * 0.08), int(H * 0.30)
    if hi <= lo + 4:
        return None
    i = int(ws[lo:hi].argmin()) + lo
    left = ws[lo:i]; right = ws[i:min(len(ws), i + int(H * 0.06))]
    if left.size < 3 or right.size < 3:
        return None
    neigh = max(float(left[-max(3, len(left) // 3):].max()), float(right.max()))
    dip = (neigh - ws[i]) / max(1.0, ws[i])
    return round(H / i, 2) if dip >= 0.30 else None


def hue_hist(rgb, m):
    H = hsv_arr(rgb)
    hh = H[:, :, 0] * 360.0 / 255.0; ss = H[:, :, 1] / 255.0; vv = H[:, :, 2]
    sel = m & (ss >= 0.15) & (vv >= 40)
    hist, _ = np.histogram(hh[sel], bins=36, range=(0, 360), weights=(ss[sel] * vv[sel]))
    return hist / (np.linalg.norm(hist) or 1.0)


def tone_stats(rgb, m):
    """主色相圆均值（只用 S≥0.15 的彩色像素）+ 饱和度中位 + 明度中位。"""
    H = hsv_arr(rgb)
    hh = H[:, :, 0] * 360.0 / 255.0; ss = H[:, :, 1] / 255.0; vv = H[:, :, 2] / 255.0
    hh, ss, vv = hh[m], ss[m], vv[m]
    sel = ss >= 0.15
    ang = np.deg2rad(hh[sel])
    hm = float(np.rad2deg(np.arctan2(np.sin(ang).mean(), np.cos(ang).mean())) % 360) if sel.any() else None
    return hm, float(np.median(ss)), float(np.median(vv))


def hue_diff(a, b):
    d = abs(a - b) % 360.0
    return min(d, 360.0 - d)


def main():
    ap = {"--dir": None, "--json": None}
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] in ap and i + 1 < len(args):
            ap[args[i]] = args[i + 1]; i += 2
        else:
            i += 1
    d = ap["--dir"]
    all_pass = True
    report = {}
    for who, rules in WHO:
        P = {}
        for v in VIEWS:
            p = os.path.join(d, "%s_%s.png" % (who, v))
            if os.path.exists(p):
                rgb, m, mode = load_mask(p)
                P[v] = (p, rgb, m, mode)
        checks = []
        checks.append(("T1 三视图齐全", len(P) == 3, "%d/3" % len(P)))
        if len(P) < 3:
            for name in ("T2 全身不裁切", "T3 身高一致", "T4 脚底基线对齐", "T5 色相一致",
                         "T6 正面服装设定", "T7 头身比", "T8 主色相不跑偏"):
                checks.append((name, False, "缺视图"))
            for n, ok, s in checks:
                print("%s %-16s %s | %s" % ("PASS" if ok else "FAIL", n, who, s))
            all_pass = False
            report[who] = {"checks": checks}
            continue
        hs, ars, margins, bottoms = [], [], [], []
        for v in VIEWS:
            _, rgb, m, mode = P[v]
            x0, y0, x1, y1 = bbox(m)
            h, w = y1 - y0 + 1, x1 - x0 + 1
            hs.append(h); ars.append(round(w / h, 3))
            margins.append((v, x0, y0, m.shape[1] - 1 - x1, m.shape[0] - 1 - y1))
            bottoms.append(m.shape[0] - 1 - y1)
        dh = (max(hs) - min(hs)) / max(hs) * 100
        dbot = max(bottoms) - min(bottoms)
        da = (max(ars) - min(ars)) / max(ars) * 100
        hists = [hue_hist(P[v][1], P[v][2]) for v in VIEWS]
        cos = min(float(np.dot(hists[0], h)) for h in hists[1:])
        ratios = [head_ratio(P[v][2]) for v in VIEWS]
        tones = [tone_stats(P[v][1], P[v][2]) for v in VIEWS]
        dhue = [round(hue_diff(tones[0][0], tones[k][0]), 1) if tones[k][0] is not None else None for k in (1, 2)]
        dsat = [round(abs(tones[0][1] - tones[k][1]), 3) for k in (1, 2)]
        dval = [round(abs(tones[0][2] - tones[k][2]), 3) for k in (1, 2)]
        checks.append(("T2 全身不裁切", all(min(mg[1:]) >= 1 for mg in margins),
                       "；".join("%s 左%d上%d右%d下%d" % mg for mg in margins)))
        checks.append(("T3 身高一致", dh <= 3.0, "h=%s 差%.1f%%(≤3%%)" % (hs, dh)))
        checks.append(("T4 脚底基线对齐", dbot <= 2, "底边距 %s 极差 %dpx(≤2)" % (bottoms, dbot)))
        # T5 色相一致
        checks.append(("T5 色相一致", cos >= 0.85, "余弦 %.2f(≥0.85)" % cos))
        # T6 正面服装
        f0, f1 = [], []
        rgb0, m0 = P["正面"][1], P["正面"][2]
        for name, y0, y1, key, need in rules:
            st = band_stats(rgb0, m0, y0, y1)
            got = st[key] if st else 0.0
            (f0 if got >= need else f1).append("%s=%.0f%%(需≥%.0f%%)" % (name, got * 100, need * 100))
        checks.append(("T6 正面服装设定", len(f1) == 0, "；".join(f0 + f1)))
        # T7 头身比
        rf = ratios[0]
        t7ok = rf is not None and 6.5 <= rf <= 8.0
        dev = []
        for k in (1, 2):
            r = ratios[k]
            dev.append("NA" if (r is None or rf is None) else "%.1f%%" % (abs(r - rf) / rf * 100))
        checks.append(("T7 头身比", t7ok, "正面 %.2f 须 6.5–8.0；侧/背 %s（偏差 %s 仅记录：颈部法对侧背/长发不稳，Q-237）" % (
            rf if rf else -1, [r if r else "NA" for r in ratios[1:]], dev)))
        t8ok = (all(x is not None and x <= 10.0 for x in dhue) and max(dsat) <= 0.10 and max(dval) <= 0.10)
        checks.append(("T8 主色相不跑偏", t8ok, "色相差 %s°(≤10) 饱和差 %s(≤0.10) 明度差 %s(≤0.10)" % (dhue, dsat, dval)))
        npass = sum(1 for _, ok, _ in checks if ok)
        nfail = len(checks) - npass
        if nfail:
            all_pass = False
        for n, ok, s in checks:
            print("%s %-16s %s | %s" % ("PASS" if ok else "FAIL", n, who, s))
        print("TURN3|who=%s|checks=%d|pass=%d|fail=%d|%s|h=%s|dh=%.1f|da=%.1f|bot=%s|cos=%.2f|ratio=%s|dhue=%s" % (
            who, len(checks), npass, nfail, "PASS" if nfail == 0 else "FAIL",
            hs, dh, da, bottoms, cos, [r if r else "NA" for r in ratios], dhue))
        report[who] = {"checks": checks, "h": hs, "dh": round(dh, 2), "da": round(da, 2),
                       "bottoms": bottoms, "cos": round(cos, 3), "ratio": ratios, "dhue": dhue,
                       "dsat": dsat, "dval": dval}
    print("TURN3|all=%s" % ("PASS" if all_pass else "FAIL"))
    if ap["--json"]:
        open(ap["--json"], "w", encoding="utf-8").write(json.dumps(report, ensure_ascii=False, indent=1))
    sys.exit(0 if all_pass else 1)


if __name__ == "__main__":
    main()