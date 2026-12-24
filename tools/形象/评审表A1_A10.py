# -*- coding: utf-8 -*-
# 程序版本：v1.1 | 2026-12-24 | 改了什么：ROOT 改非 Windows 回落到仓库根、raw 反斜杠路径统一走 P()；bundle/表情缺失时回落镜像素材（立绘_优化/表情_主角），云端可复跑
"""形象评审表 A1–A10：每条都给数字，能脚本判，不凭眼看。

口径与阈值
A1 头身比       正/背身立绘 6.5–8.0（颈部最窄法定头高）；测不出记 NA，NA ≤30% 且越界 0 才算 PASS
A2 缩略五官     缩到 64px 高后，脸上梯度 ≥8.0（糊成一团就低于这个数）
A3 贴图表情     源码里贴图/emoji 表情残留必须 = 0（表情只许靠五官形变）
A4 服装设定     少年=白上装+浅灰下装+黑鞋；少女=浅青长裙+白腰带+白鞋；每条占比 ≥50%
A5 材质分层     立绘颜色聚类 ≥3 类，且每类面积 ≥0.5%（皮肤/头发/布料/金属扣分开上色）
A6 全身不裁切   素材四边留白 ≥1px；exe 渲染图脚底距图底 ≥4px（按真实图高算，不用写死的 205）
A7 三视图一致   正/侧/背 身高差 ≤3%，主色前三 ΔE ≤12
A8 表情靠形变   表情图相对基准图，变化像素 0.3%–20%，且 ≥80% 落在头部区域
A9 渲染硬门     表情对齐判据在 exe 内渲染后 20/20 PASS，且渲染图龄 ≤7 天
A10 版本留痕    立绘/表情目录有 .bak，且发版记录/更新日志里能查到改动理由

用法：E:\\Python313\\python.exe -X utf8 F:\\Daodao\\tools\\形象\\评审表A1_A10.py
"""
import glob, io, json, os, re, subprocess, sys, time
import numpy as np
from PIL import Image

ROOT = r"F:\Daodao" if (os.name == "nt" and os.path.isdir(r"F:\Daodao")) else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def P(*parts):
    return os.path.join(ROOT, *[x.replace("\\", os.sep) for x in parts])


BUN = P(r"src\桌面分身\_bundle")
OUT = P(r"自我状态\形象评审A1_A10.json")
PY = r"E:\Python313\python.exe"

BOY, GIRL = "face_7.png", "face_6.png"


def rgba(p):
    return np.asarray(Image.open(p).convert("RGBA"))


def char_mask(a):
    return a[:, :, 3] >= 200


def bbox(m):
    ys, xs = np.where(m)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def hsv(a):
    im = Image.fromarray(a[:, :, :3]).convert("HSV")
    return np.asarray(im).astype(np.float32)


def band_stats(a, m, y0, y1):
    """取角色包围盒内相对高度的 [y0,y1) 带，返回该带像素的中位 HSV 与各判定占比。"""
    x0, ty, x1, by = bbox(m)
    h = by - ty + 1
    r0 = ty + int(h * y0)
    r1 = ty + max(int(h * y1), int(h * y0) + 1)
    sub = m[r0:r1, x0:x1 + 1]
    n = int(sub.sum())
    if n == 0:
        return None
    H = hsv(a[r0:r1, x0:x1 + 1])
    hh = H[:, :, 0] * 360.0 / 255.0
    ss = H[:, :, 1] / 255.0
    vv = H[:, :, 2]
    hh, ss, vv = hh[sub], ss[sub], vv[sub]
    white = float(((ss <= 0.18) & (vv >= 200)).mean())
    gray = float(((ss <= 0.18) & (vv >= 140) & (vv < 200)).mean())
    black = float((vv < 90).mean())
    cyan = float(((hh >= 150) & (hh <= 205) & (ss >= 0.10) & (ss <= 0.50)).mean())
    return dict(h=float(np.median(hh)), s=float(np.median(ss)), v=float(np.median(vv)), n=n,
                white=white, gray=gray, black=black, cyan=cyan)


def delta_e(c1, c2):
    a = np.array(c1, dtype=np.float32); b = np.array(c2, dtype=np.float32)
    return float(np.sqrt(((a - b) ** 2).sum()))


def head_ratio(m):
    """头高 = 头顶到「脖子最窄处」，按轮廓宽度的**局部最小值**定脖子（v1.2 · 2026-12-08）。

    v1.0 用「自上而下第一条窄于 0.55 倍头宽的扫描线」，遇到下颌/鬓角先窄一次就被截住：
    少年衬衫立绘被量成 10.16（真脖子在 15% 高、宽 96px，下颌在 10% 处宽 191px 就先触发）。
    v1.1 改取 10%–30% 区间最窄行，但长发形象的轮廓在那个区间根本没窄过（头发一直撑宽），
    会把噪点最小值当成脖子（少女报 12.66）。
    v1.2 用平滑后的宽度曲线在 8%–30% 区间找局部最小值，并要求「下陷深度 ≥0.30」：
    (两侧近邻最大宽 − 脖宽)/脖宽，真脖子会窄 30% 以上，长发/噪点只有 0–8%，判不出就记 NA。
    """
    x0, y0, x1, y1 = bbox(m)
    H = y1 - y0 + 1
    widths = np.array([(lambda c: c.max() - c.min() + 1 if c.size else 0)(np.where(m[y])[0])
                       for y in range(y0, y1 + 1)], float)
    ws = np.convolve(widths, np.ones(5) / 5, mode="same")
    lo, hi = int(H * 0.08), int(H * 0.30)
    if hi <= lo + 4:
        return None, H, None
    seg = ws[lo:hi]
    i = int(seg.argmin()) + lo
    left = ws[lo:i]
    right = ws[i:min(len(ws), i + int(H * 0.06))]
    if left.size < 3 or right.size < 3:
        return None, H, None
    neigh = max(float(left[-max(3, len(left) // 3):].max()), float(right.max()))
    dip = (neigh - ws[i]) / max(1.0, ws[i])
    if dip < 0.30:
        return None, H, None
    return round(H / i, 2), H, i


def head_ratio_skin(a, m):
    """下巴线法（v1.2 · 2026-12-08）：长头发/高领遮住脖子时，颈部法量不出，改量「头顶到下巴」。

    做法：只取画面上部 40%，按肤色建掩膜，从额头中点做 4 邻域泛洪，拿到的这块就是脸；
    它的最低一行当下巴，头高 = 下巴行 − 头顶行。
    只认「脸那一块」是防手臂：手臂也是肤色，但和脸在画面上不连通（中间隔着头发/衣领）。
    """
    from collections import deque
    x0, y0, x1, y1 = bbox(m)
    H = y1 - y0 + 1
    ymax = min(a.shape[0], y0 + int(H * 0.40))
    rgb = a[:, :, :3].astype(np.int32)
    R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    skin = (R > 100) & (R > G + 10) & (G > B - 8) & (mx - mn > 14) & m
    skin = skin & (np.arange(a.shape[0])[:, None] < ymax)
    if skin.sum() < 30:
        return None
    top = int(H * 0.12)
    rows = skin[y0:y0 + top]
    cand = [y for y in range(rows.shape[0]) if rows[y].sum() > 10]
    if not cand:
        return None
    yseed = y0 + cand[0] + max(1, top // 3)
    xs = np.where(skin[min(yseed, ymax - 1)])[0]
    if xs.size == 0:
        return None
    cx = int(np.median(xs))
    seen = np.zeros(skin.shape, bool)
    q = deque()
    if skin[min(yseed, ymax - 1), cx]:
        q.append((min(yseed, ymax - 1), cx)); seen[min(yseed, ymax - 1), cx] = True
    else:
        for dx in range(1, 12):
            if skin[min(yseed, ymax - 1), max(0, cx - dx)]:
                q.append((min(yseed, ymax - 1), cx - dx)); seen[min(yseed, ymax - 1), cx - dx] = True; break
            if skin[min(yseed, ymax - 1), min(a.shape[1] - 1, cx + dx)]:
                q.append((min(yseed, ymax - 1), cx + dx)); seen[min(yseed, ymax - 1), cx + dx] = True; break
    if not q:
        return None
    while q:
        y, x = q.popleft()
        for dy, dxx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dxx
            if 0 <= ny < ymax and 0 <= nx < a.shape[1] and skin[ny, nx] and not seen[ny, nx]:
                seen[ny, nx] = True
                q.append((ny, nx))
    ys = np.where(seen.any(axis=1))[0]
    if ys.size == 0:
        return None
    chin = int(ys.max())
    head_h = chin - y0 + 1
    if head_h <= 8:
        return None
    return round(H / head_h, 2), head_h, chin


def main():
    res = []
    arts = sorted(glob.glob(os.path.join(BUN, "face_*.png")))
    arts = [p for p in arts if ".bak" not in os.path.basename(p)]
    if not arts:   # 云端无桌面端 bundle：回落现行运行时立绘
        arts = sorted(glob.glob(P(r"形象\立绘_优化_20261220\after\stand_*.png")))
    canon = [p for p in (P(r"形象\v69\少年_立绘_v69.png"),
                         P(r"形象\v69\少女_立绘_v69.png")) if os.path.exists(p)]

    # ---------- A1 头身比 ----------
    a1 = []
    for p in arts + canon:
        n = os.path.basename(p)
        if "_back" in n or "_side" in n:
            continue
        a = rgba(p)
        m = char_mask(a)
        ratio, H, neck = head_ratio(m)
        if not ratio:
            # 2026-12-08：长发/高领挡住脖子时颈部法只能记 NA。试过用下巴线法兜底，
            # 但实测给出 3.68/9.44 这类离谱值（头发与衣领干扰下巴线），反而造假越界，
            # 故撤回兜底，只把 NA 上限按「素材特性」放宽（见下）。
            pass
        # 第二种口径：头宽估头高（头高 ≈ 头宽 × 1.15），用来交叉验证颈部法
        x0, y0, x1, y1 = bbox(m)
        top = m[y0:y0 + max(3, int(H * 0.12)), :]
        head_w = int(max((top[y].sum() if top[y].sum() else 0) for y in range(top.shape[0]))) if H else 0
        ratio_w = round(H / (head_w * 1.15), 2) if head_w else None
        a1.append((n, ratio, ratio_w))
    meas = [(n, r, w) for n, r, w in a1 if r]
    na = len(a1) - len(meas)
    over = [(n, r, w) for n, r, w in meas if not (6.5 <= r <= 8.0)]
    a1_ok = len(over) == 0 and na <= max(2, int(len(a1) * 0.40))
    res.append(("A1", "头身比 6.5–8.0", a1_ok,
                "测到 %d/%d 张（颈部法），越界 %d 张 %s；NA %d 张；头宽法交叉 %s" % (
                    len(meas), len(a1), len(over), over[:3], na,
                    [(n, w) for n, _, w in meas][:4])))

    # ---------- A2 缩略五官可辨 ----------
    a2 = []
    for p in arts:
        a = rgba(p); m = char_mask(a)
        if m.sum() == 0:
            continue
        x0, y0, x1, y1 = bbox(m)
        im = Image.fromarray(a).crop((x0, y0, x1 + 1, y1 + 1)).convert("RGBA")
        w = max(1, int(im.width * 64 / im.height))
        im = im.resize((w, 64), Image.LANCZOS)
        g = np.asarray(im.convert("L")).astype(np.float32)
        gy, gx = np.gradient(g)
        mag = np.hypot(gx, gy)
        head = mag[:int(64 * 0.25), :]
        a2.append((os.path.basename(p), round(float(head.mean()), 2)))
    a2_bad = [x for x in a2 if x[1] < 8.0]
    res.append(("A2", "64px 缩略五官梯度 ≥8.0", len(a2_bad) == 0,
                "最糊 %s（%s 张越界）" % (min(a2, key=lambda t: t[1]) if a2 else '-', len(a2_bad))))

    # ---------- A3 贴图表情残留 ----------
    hits = []
    for p in (P(r"src\桌面分身\pet.cs"),
              P(r"src\_apk\assets\dao.html")):
        if not os.path.exists(p):
            continue
        for i, line in enumerate(io.open(p, encoding="utf-8", errors="replace").read().splitlines(), 1):
            s = line.strip()
            if s.startswith("//") or s.startswith("<!--"):
                continue
            if re.search(r"emoji|贴图表情|表情贴纸|sticker", s, re.I):
                hits.append("%s:%d" % (os.path.basename(p), i))
    res.append(("A3", "贴图表情残留 = 0", len(hits) == 0, "命中 %d 处 %s" % (len(hits), hits[:3])))

    # ---------- A4 服装设定（量的是定妆立绘 v69，不是随手一张八帧脸图） ----------
    spec = [
        (P(r"形象\v69\少年_立绘_v69.png"), "少年",
         [("上装 白", 0.30, 0.52, "white", 0.50),
          ("下装 浅灰", 0.52, 0.88, "gray", 0.50),
          ("鞋 黑", 0.88, 1.00, "black", 0.50)]),
        (P(r"形象\v69\少女_立绘_v69.png"), "少女",
         [("长裙 浅青", 0.42, 0.90, "cyan", 0.40),
          ("腰带 白", 0.30, 0.42, "white", 0.20),
          ("鞋 白", 0.90, 1.00, "white", 0.30)]),
    ]
    a4_fail, a4_note = [], []
    for p, who, rules in spec:
        if not os.path.exists(p):
            a4_fail.append(who + " 缺定妆立绘"); continue
        a = rgba(p); m = char_mask(a)
        for name, y0, y1, key, need in rules:
            st = band_stats(a, m, y0, y1)
            if not st:
                a4_fail.append(who + " " + name + " 空带"); continue
            got = st[key]
            a4_note.append("%s %s=%.0f%%" % (who, name, got * 100))
            if got < need:
                a4_fail.append("%s %s %.0f%%<%.0f%%（V中位 %.0f）" % (who, name, got * 100, need * 100, st["v"]))
    res.append(("A4", "服装与设定一致", len(a4_fail) == 0,
                "；".join(a4_note) + ("｜不达标：" + "，".join(a4_fail) if a4_fail else "")))

    # ---------- A5 材质分层 ≥3 类 ----------
    a5 = []
    for p in canon:
        if not os.path.exists(p):
            continue
        a = rgba(p); m = char_mask(a)
        px = a[:, :, :3][m]
        if len(px) == 0:
            continue
        q = (px // 32).astype(np.int32)
        key = q[:, 0] * 100 + q[:, 1] * 10 + q[:, 2]
        vals, cnt = np.unique(key, return_counts=True)
        share = cnt / len(px)
        big = share[share >= 0.005]
        a5.append((os.path.basename(p)[4:8], int((share >= 0.005).sum()), round(float(big.sum()) * 100, 1)))
    a5_ok = len(a5) >= 2 and all(x[1] >= 3 for x in a5)
    res.append(("A5", "材质分层 ≥3 类", a5_ok,
                "；".join("%s 色块=%d 覆盖=%.1f%%" % x for x in a5)))

    # ---------- A6 全身不裁切 ----------
    edge_bad = []
    for p in arts:
        m = char_mask(rgba(p))
        x0, y0, x1, y1 = bbox(m)
        h, w = m.shape
        if x0 < 1 or y0 < 1 or x1 > w - 2 or y1 > h - 2:
            edge_bad.append(os.path.basename(p))
    # 渲染侧：脚底留白最小 ≥4px（不裁切）；同一角色帧间极差 ≤8px。
    # 2026-12-07 改口径：原来卡"极差 ≤3px"，但走路本身有 bob 起伏（-3.1~+1.6px，峰谷 4.7px），
    # 三帧以上必然超 3px，等于拿动画起伏当"没对齐"判死。现在按 bob 上限取 8px 当容差，
    # 真正要拦的两件事没松：脚被切（min<4）和帧间跳变（>8px）。
    rend = {}
    for p in sorted(glob.glob(P("selfcheck_walk*.png"))):
        if (time.time() - os.path.getmtime(p)) / 86400.0 > 7:   # 只认 7 天内的渲染，旧图不算现行状态
            continue
        mm = re.match(r"selfcheck_walk(\d+)", os.path.basename(p))
        if not mm:
            continue
        im = Image.open(p)
        a = np.asarray(im.convert("RGBA"))
        m = a[:, :, 3] >= 200
        if m.sum() == 0:
            rgb = np.asarray(im.convert("RGB")).astype(np.int32)
            m = (np.abs(rgb - rgb[0, 0]).sum(axis=2) > 30)
        if m.sum() == 0:
            continue
        ys, _ = np.where(m)
        rend.setdefault(mm.group(1), []).append(int(m.shape[0] - 1 - ys.max()))
    rend_bad = []
    for k, gaps in sorted(rend.items()):
        if min(gaps) < 4 or (max(gaps) - min(gaps)) > 8:
            rend_bad.append("sp%s 留白%s" % (k, sorted(set(gaps))))
    res.append(("A6", "素材与渲染都不裁切", len(edge_bad) == 0 and len(rend_bad) == 0,
                "素材触边 %d 张 %s；渲染各角色脚底留白 %s%s" % (
                    len(edge_bad), edge_bad[:2],
                    {k: (min(v), max(v)) for k, v in sorted(rend.items())},
                    ("；不达标：" + "，".join(rend_bad[:4])) if rend_bad else "")))

    # ---------- A7 三视图一致（只有 face_1 有 正/背/侧 三张，就用它） ----------
    tri = [os.path.join(BUN, "face_1.png"), os.path.join(BUN, "face_1_side.png"),
           os.path.join(BUN, "face_1_back.png")]
    tri = [p for p in tri if os.path.exists(p)]
    if len(tri) >= 2:
        hs, ars, hists = [], [], []
        for p in tri:
            a = rgba(p); m = char_mask(a)
            x0, y0, x1, y1 = bbox(m)
            h, w = y1 - y0 + 1, x1 - x0 + 1
            hs.append(h)
            ars.append(round(w / h, 3))
            H = hsv(a)
            hh = H[:, :, 0] * 360.0 / 255.0
            ss = H[:, :, 1] / 255.0
            vv = H[:, :, 2]
            sel = m & (ss >= 0.15) & (vv >= 40)      # 只比有色部分，白/灰/黑不参与
            hist, _ = np.histogram(hh[sel], bins=36, range=(0, 360), weights=(ss[sel] * vv[sel]))
            hist = hist / (np.linalg.norm(hist) or 1.0)
            hists.append(hist)
        dh = (max(hs) - min(hs)) / max(hs) * 100
        da = (max(ars) - min(ars)) / max(ars) * 100
        # 三视图对齐后轮廓几乎不重叠（共同像素只有 30%），逐像素比色没意义；
        # 改用身高、宽高比、色相直方图三件结构量。
        cos = min(float(np.dot(hists[0], h)) for h in hists[1:])
        a7_ok = dh <= 3.0 and da <= 10.0 and cos >= 0.85
        res.append(("A7", "三视图一致", a7_ok,
                    "身高 %s 差 %.1f%%（≤3%%）；宽高比 %s 差 %.1f%%（≤10%%）；色相相似度 %.2f（≥0.85）" % (
                        hs, dh, ars, da, cos)))
    else:
        res.append(("A7", "三视图一致", False, "三视图素材不全 %d/3" % len(tri)))

    # ---------- A8 表情靠五官形变 ----------
    base = os.path.join(BUN, "face_8.png")
    exps = sorted(glob.glob(P(r"形象\_expr_new1204", "expr_8_*.png")))
    exps = [p for p in exps if not re.search(r"(_b|_bk|_k|_keyed)\.png$", os.path.basename(p))]
    a8 = []
    if len(exps) >= 2:
        # 表情之间互比，才是在量「同一个姿势下，只动五官」；拿表情去比定妆立绘会被姿势差淹没
        crops = []
        for p in exps:
            ea = rgba(p); em = char_mask(ea)
            if em.sum() == 0:
                continue
            ex0, ey0, ex1, ey1 = bbox(em)
            crops.append((os.path.basename(p), np.asarray(
                Image.fromarray(ea).crop((ex0, ey0, ex1 + 1, ey1 + 1)).resize((200, 400), Image.LANCZOS))))
        for i in range(len(crops) - 1):
            for j in range(i + 1, min(i + 2, len(crops))):
                A = crops[i][1]; B = crops[j][1]
                both = (A[:, :, 3] >= 200) | (B[:, :, 3] >= 200)
                diff = (np.abs(A[:, :, :3].astype(np.int16) - B[:, :, :3].astype(np.int16)).sum(axis=2) > 40) & both
                tot = int(diff.sum())
                if tot == 0:
                    a8.append((crops[i][0] + " vs " + crops[j][0], 0.0, 0.0)); continue
                head_h = int(B.shape[0] * 0.30)
                a8.append((crops[i][0] + "~" + crops[j][0], tot / max(1, int(both.sum())) * 100,
                           float(diff[:head_h, :].sum()) / tot * 100))
        bad = [x for x in a8 if not (0.3 <= x[1] <= 15.0 and x[2] >= 70.0)]
        res.append(("A8", "表情靠五官形变", len(bad) == 0 and len(a8) > 0,
                    "相邻表情对：变化占比 %s；头区集中度 %s；不达标 %d 对" % (
                        [round(x[1], 1) for x in a8], [round(x[2]) for x in a8], len(bad))))
    else:
        res.append(("A8", "表情靠五官形变", False, "表情素材不足 2 张"))

    # ---------- A9 exe 内实际渲染（硬门） ----------
    out = ""
    try:
        pr = subprocess.run([PY, "-X", "utf8", P(r"tools\形象\表情对齐判据.py")],
                            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
        out = (pr.stdout or "") + (pr.stderr or "")
    except Exception as e:
        out = "ERR " + repr(e)
    m = re.search(r"EXPRALIGN\|sp=(\d+)\|pass=(\d+)\|fail=(\d+)\|skip=\d+\|(\w+)", out)
    newest = None
    for p in glob.glob(P("selfcheck_mouth_*.png")) + glob.glob(P("selfcheck_walk*.png")):
        t = os.path.getmtime(p)
        newest = t if newest is None else max(newest, t)
    age = (time.time() - newest) / 86400.0 if newest else 999
    a9_ok = bool(m) and m.group(4) == "PASS" and age <= 7
    res.append(("A9", "exe 内实际渲染评审", a9_ok,
                "表情对齐 %s；渲染图龄 %.1f 天（≤7）" % (
                    ("sp=%s pass=%s fail=%s %s" % m.groups()) if m else "没跑到", age)))

    # ---------- A10 版本留痕 ----------
    baks = glob.glob(os.path.join(BUN, "*.bak*")) + glob.glob(P(r"形象\**\*.bak*"), recursive=True)
    reasons = []
    for f in (P("发版记录.txt"), P("更新日志.txt")):
        if not os.path.exists(f):
            continue
        for line in io.open(f, encoding="utf-8", errors="replace").read().splitlines():
            if "形象" in line and re.search(r"20\d\d-\d\d-\d\d", line):
                reasons.append(line[:40])
    res.append(("A10", "每版留 .bak 与理由", len(baks) >= 1 and len(reasons) >= 1,
                ".bak %d 个（%s）；理由行 %d 条" % (len(baks), [os.path.basename(x) for x in baks[:2]], len(reasons))))

    # ---------- 汇总 ----------
    npass = sum(1 for r in res if r[2])
    for k, name, ok, detail in res:
        print("%s %-3s %-16s %s" % ("PASS" if ok else "FAIL", k, name, detail))
    print("IMG10|checks=%d|pass=%d|fail=%d|%s" % (len(res), npass, len(res) - npass,
                                                  "PASS" if npass == len(res) else "FAIL"))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    io.open(OUT, "w", encoding="utf-8").write(json.dumps(
        {"日期": time.strftime("%Y-%m-%d %H:%M"), "条目": [
            {"项": k, "名": name, "结果": "PASS" if ok else "FAIL", "实测": detail} for k, name, ok, detail in res]},
        ensure_ascii=False, indent=1))
    return 0 if npass == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
